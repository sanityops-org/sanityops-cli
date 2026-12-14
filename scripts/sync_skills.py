#!/usr/bin/env python3
"""Sync vendor skills from the sanityops-inspector repository into the CLI package.

Copies the ``sanityops-inspect-only`` component (v5: ``COMPONENT.md`` +
``checklists/`` + ``packages/``), the ``sanityops-extract-only`` component and
the optional ``sanityops-relevance-only`` impact-mapping component into
``src/sanityops_cli/skills/`` and records the source provenance (remote URL,
commit SHA, content hashes) in ``VERSION.json``.

The vendored directory names match the upstream component names, which are
also the names the CLI agents, the prompt contracts, and the skill runtime use.
The component entry file is vendored as ``SKILL.md`` because the CLI's
``SkillManager`` discovers skills by a ``SKILL.md`` inside each directory.

All three components are vendored from upstream; ``--check`` verifies that the
vendored content has not drifted from the recorded state.

Layout history: v5.2 (2026-12) made ``sanityops-inspector`` the only
discoverable skill and moved the per-stage documents to
``skills/sanityops-inspector/components/<name>/COMPONENT.md``. v5.0 used
``skills/<name>/SKILL.md`` with ``checklists/`` + ``packages/`` instead of the
pre-v5 ``references/*.v2.md``. The resolver below accepts both layouts and
only requires the entry file plus at least one asset directory.

After changing the vendored content, run the tests: the CLI runtime rewrites in
``src/sanityops_cli/inspect_pipeline/skill_runtime.py`` are coupled to the
vendored skill's wording, and the drift test fails when a guarded pattern moves.

Usage:
    python scripts/sync_skills.py --source /path/to/sanityops-inspector
    python scripts/sync_skills.py --check                    # hash-only drift check
    python scripts/sync_skills.py --source ... --check       # drift + upstream commit
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

REPO_ROOT = Path(__file__).resolve().parent.parent
DEST_DIR = REPO_ROOT / "src" / "sanityops_cli" / "skills"
VERSION_FILE = DEST_DIR / "VERSION.json"

# Path inside the source repo holding the component documents. Upstream v5.2
# made ``sanityops-inspector`` the only discoverable skill and moved the
# per-stage documents under ``components/`` with a ``COMPONENT.md`` entry file;
# earlier revisions kept ``skills/<name>/SKILL.md``.
SOURCE_SKILLS_PREFIX = "plugins/sanityops-inspector/skills"
SOURCE_COMPONENTS_PREFIX = f"{SOURCE_SKILLS_PREFIX}/sanityops-inspector/components"
#: Candidate (directory, entry file) layouts, current first.
SOURCE_LAYOUTS = (
    (SOURCE_COMPONENTS_PREFIX, "COMPONENT.md"),
    (SOURCE_SKILLS_PREFIX, "SKILL.md"),
)
#: Asset directories the inspect skill must carry. v5 uses ``checklists/`` and
#: ``packages/``; the pre-v5 layout used ``references/``. Requiring one of them
#: catches an upstream layout change before a half-empty skill is vendored.
SOURCE_ASSET_DIRS = ("checklists", "packages", "references")
# Vendored entry name inside src/sanityops_cli/skills/<name>/. SkillManager keys
# skills by directory name and requires a SKILL.md, so the upstream component
# entry file is vendored under this name.
VENDORED_ENTRY_NAME = "SKILL.md"
# Vendored names inside src/sanityops_cli/skills/. SkillManager keys skills by
# directory name, so these must match the names in the agent prompts.
VENDORED_SKILL_DIR = "sanityops-inspect-only"
VENDORED_EXTRACT_DIR = "sanityops-extract-only"
VENDORED_RELEVANCE_DIR = "sanityops-relevance-only"

#: Canonical upstream URL. The repository was renamed; a clone whose origin
#: still points at the retired name records the canonical URL instead.
CANONICAL_UPSTREAM_URL = "https://github.com/sanityops-org/sanityops-inspector.git"
_RETIRED_REPO_PATH = "sanityops-org/sanityops-inspect-lite"


def _sha256_of(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _fail(message: str) -> None:
    """Print an error to stderr and exit 1."""
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def _clean_url(url: str) -> str:
    """Strip authentication credentials (e.g. tokens/passwords) from URL."""
    parsed = urlsplit(url)
    if parsed.username or parsed.password:
        netloc = parsed.hostname or ""
        if parsed.port:
            netloc = f"{netloc}:{parsed.port}"
        return urlunsplit((parsed.scheme, netloc, parsed.path, parsed.query, parsed.fragment))
    return url


def _canonical_source_url(url: str) -> str:
    """Map the retired repository URL to its renamed canonical URL."""
    path = urlsplit(url).path.rstrip("/")
    if path.endswith(".git"):
        path = path[: -len(".git")]
    if path.endswith(_RETIRED_REPO_PATH):
        return CANONICAL_UPSTREAM_URL
    return url


def _recorded_hashes_match(manifest: dict) -> bool:
    """True when the vendored content still matches VERSION.json."""
    items = manifest.get("items", {})
    skill_dir = DEST_DIR / VENDORED_SKILL_DIR
    if not skill_dir.is_dir():
        return False
    recorded_skill_sha = items.get(VENDORED_SKILL_DIR, {}).get("sha256")
    if not recorded_skill_sha or recorded_skill_sha != _dir_hash(skill_dir):
        return False

    extract_item = items.get(VENDORED_EXTRACT_DIR, {})
    if extract_item.get("type") == "synced":
        recorded_extract_sha = extract_item.get("sha256")
        extract_dir = DEST_DIR / VENDORED_EXTRACT_DIR
        if (
            not recorded_extract_sha
            or not extract_dir.is_dir()
            or recorded_extract_sha != _dir_hash(extract_dir)
        ):
            return False

    relevance_item = items.get(VENDORED_RELEVANCE_DIR, {})
    if relevance_item.get("type") == "synced":
        recorded_relevance_sha = relevance_item.get("sha256")
        relevance_dir = DEST_DIR / VENDORED_RELEVANCE_DIR
        if (
            not recorded_relevance_sha
            or not relevance_dir.is_dir()
            or recorded_relevance_sha != _dir_hash(relevance_dir)
        ):
            return False
    return True


def _dir_hash(directory: Path) -> str:
    """Stable hash over all files in a directory (sorted relative paths)."""
    entries: list[str] = []
    for path in sorted(directory.rglob("*")):
        if path.is_file():
            entries.append(f"{path.relative_to(directory)}:{_sha256_of(path.read_bytes())}")
    return _sha256_of("\n".join(entries).encode())


def _git(args: list[str], cwd: Path) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def _is_git_checkout(path: Path) -> bool:
    """True when ``path`` is a git working tree (``.git`` may be a file).

    ``_git`` uses ``check=True``, so a failed probe raises
    ``CalledProcessError``. ``SystemExit`` is caught defensively in case the
    probe is ever changed to exit instead of raising.
    """
    try:
        _git(["rev-parse", "--git-dir"], path)
    except (subprocess.CalledProcessError, FileNotFoundError, SystemExit):
        return False
    return True


def _frontmatter_version(skill_md: Path) -> str | None:
    for line in skill_md.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("version:"):
            return stripped.split(":", 1)[1].strip().strip('"')
        if stripped and not stripped.startswith("---") and ":" not in stripped:
            break  # frontmatter ended
    return None


def _resolve_source_skill(source: Path, name: str) -> tuple[Path, str] | None:
    """Return ``(directory, entry_file)`` for an upstream component, or None."""
    for prefix, entry in SOURCE_LAYOUTS:
        candidate = source / prefix / name
        if (candidate / entry).is_file():
            return candidate, entry
    return None


def _vendor_tree(skill_src: Path, entry_file: str, dest: Path) -> None:
    """Copy an upstream component tree, vendoring its entry file as SKILL.md."""
    import shutil

    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    for item in skill_src.rglob("*"):
        if not item.is_file():
            continue
        rel = item.relative_to(skill_src)
        if rel == Path(entry_file):
            rel = Path(VENDORED_ENTRY_NAME)
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(item.read_bytes())


def sync(source: Path, force: bool = False) -> bool:
    """Vendor the skill content.

    Returns ``True`` when files were written and ``False`` when the recorded
    commit and content hashes are already current. A no-op sync is a
    successful run; the return value is informational.
    """
    if not _is_git_checkout(source):
        _fail(f"source path is not a git checkout: {source}")
    resolved = _resolve_source_skill(source, VENDORED_SKILL_DIR)
    if resolved is None:
        looked = ", ".join(f"{prefix}/{VENDORED_SKILL_DIR}/{entry}"
                           for prefix, entry in SOURCE_LAYOUTS)
        _fail(f"skill not found under {source}; looked for: {looked}")
    skill_src, skill_entry = resolved
    asset_dirs = [name for name in SOURCE_ASSET_DIRS if (skill_src / name).is_dir()]
    if not asset_dirs:
        _fail(
            f"no rule assets found under {skill_src}; looked for directories: "
            + ", ".join(SOURCE_ASSET_DIRS)
        )

    upstream_commit = _git(["rev-parse", "HEAD"], source)
    if not force and VERSION_FILE.is_file():
        try:
            current_manifest = json.loads(VERSION_FILE.read_text(encoding="utf-8"))
            if (
                current_manifest.get("source", {}).get("commit") == upstream_commit
                and _recorded_hashes_match(current_manifest)
            ):
                print(f"already up-to-date at commit {upstream_commit[:12]}")
                return False
            if current_manifest.get("source", {}).get("commit") == upstream_commit:
                print("recorded commit is current but vendored content drifted; re-vendoring")
        except Exception:
            pass

    # Vendor the inspect component (clean replace).
    skill_dest = DEST_DIR / VENDORED_SKILL_DIR
    _vendor_tree(skill_src, skill_entry, skill_dest)

    # Vendor the extract-only component (clean replace if present in source).
    extract_dest = DEST_DIR / VENDORED_EXTRACT_DIR
    extract_version = "unknown"
    has_extract = False
    resolved_extract = _resolve_source_skill(source, VENDORED_EXTRACT_DIR)
    if resolved_extract is not None:
        extract_src, extract_entry = resolved_extract
        has_extract = True
        _vendor_tree(extract_src, extract_entry, extract_dest)
        extract_version = _frontmatter_version(extract_dest / VENDORED_ENTRY_NAME) or "unknown"

    # Vendor the optional relevance component (clean replace if present).
    relevance_dest = DEST_DIR / VENDORED_RELEVANCE_DIR
    relevance_version = "unknown"
    has_relevance = False
    resolved_relevance = _resolve_source_skill(source, VENDORED_RELEVANCE_DIR)
    if resolved_relevance is not None:
        relevance_src, relevance_entry = resolved_relevance
        has_relevance = True
        _vendor_tree(relevance_src, relevance_entry, relevance_dest)
        relevance_version = (
            _frontmatter_version(relevance_dest / VENDORED_ENTRY_NAME) or "unknown"
        )

    version = _frontmatter_version(skill_dest / VENDORED_ENTRY_NAME) or "unknown"
    raw_url = _git(["remote", "get-url", "origin"], source)
    clean_url = _canonical_source_url(_clean_url(raw_url))
    manifest_items = {
        VENDORED_SKILL_DIR: {
            "type": "synced",
            "version": version,
            "sha256": _dir_hash(skill_dest),
        },
    }
    if has_extract:
        manifest_items[VENDORED_EXTRACT_DIR] = {
            "type": "synced",
            "version": extract_version,
            "sha256": _dir_hash(extract_dest),
        }
    else:
        manifest_items[VENDORED_EXTRACT_DIR] = {"type": "local"}

    if has_relevance:
        manifest_items[VENDORED_RELEVANCE_DIR] = {
            "type": "synced",
            "version": relevance_version,
            "sha256": _dir_hash(relevance_dest),
        }
    else:
        manifest_items[VENDORED_RELEVANCE_DIR] = {"type": "local"}

    manifest = {
        "source": {
            "url": clean_url,
            "commit": upstream_commit,
            "synced_at": datetime.now(UTC).isoformat(timespec="seconds"),
        },
        "items": manifest_items,
    }
    VERSION_FILE.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"synced from {manifest['source']['commit'][:12]} ({manifest['source']['url']})")
    print(f"  skill:     {skill_dest} (version {version})")
    if has_extract:
        print(f"  extract:   {extract_dest} (version {extract_version})")
    if has_relevance:
        print(f"  relevance: {relevance_dest} (version {relevance_version})")
    print(f"  assets:    {', '.join(asset_dirs)}")
    return True


def check(source: Path | None = None) -> int:
    """Verify the vendored tree against VERSION.json.

    ``source`` adds the recorded-commit comparison; ``None`` runs the hash-only
    check used by CI.
    """
    if not VERSION_FILE.is_file():
        print(f"drift: {VERSION_FILE} missing — run sync_skills.py")
        return 1
    manifest = json.loads(VERSION_FILE.read_text(encoding="utf-8"))
    items = manifest.get("items", {})
    problems: list[str] = []

    recorded_skill = items.get(VENDORED_SKILL_DIR, {})
    current_skill_hash = _dir_hash(DEST_DIR / VENDORED_SKILL_DIR)
    if recorded_skill.get("sha256") != current_skill_hash:
        problems.append(f"{VENDORED_SKILL_DIR} content drift")

    recorded_extract = items.get(VENDORED_EXTRACT_DIR, {})
    if recorded_extract.get("type") == "synced":
        extract_path = DEST_DIR / VENDORED_EXTRACT_DIR
        if extract_path.is_dir():
            if recorded_extract.get("sha256") != _dir_hash(extract_path):
                problems.append(f"{VENDORED_EXTRACT_DIR} content drift")
        else:
            problems.append(f"{VENDORED_EXTRACT_DIR} missing")

    recorded_relevance = items.get(VENDORED_RELEVANCE_DIR, {})
    if recorded_relevance.get("type") == "synced":
        relevance_path = DEST_DIR / VENDORED_RELEVANCE_DIR
        if relevance_path.is_dir():
            if recorded_relevance.get("sha256") != _dir_hash(relevance_path):
                problems.append(f"{VENDORED_RELEVANCE_DIR} content drift")
        else:
            problems.append(f"{VENDORED_RELEVANCE_DIR} missing")

    if source is not None:
        if not source.is_dir():
            problems.append(f"source path is not a valid directory: {source}")
        elif not _is_git_checkout(source):
            problems.append(f"source path is not a git checkout: {source}")
        else:
            upstream_commit = _git(["rev-parse", "HEAD"], source)
            if manifest.get("source", {}).get("commit") != upstream_commit:
                problems.append(
                    f"upstream moved: VERSION.json pinned at "
                    f"{manifest.get('source', {}).get('commit', '?')[:12]}, "
                    f"source repo at {upstream_commit[:12]}"
                )

    for problem in problems:
        print(f"drift: {problem}")
    if not problems:
        print("vendor state clean")
        return 0
    return 1


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source",
        type=Path,
        help="Path to the sanityops-inspector repository checkout (required to sync)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help=(
            "Verify vendored content matches VERSION.json instead of syncing; "
            "with --source, also verify the recorded commit is current"
        ),
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Force sync even if source commit matches recorded commit",
    )
    args = parser.parse_args()

    source = args.source.resolve() if args.source else None
    if args.check:
        if args.source is not None and not source.is_dir():
            _fail(f"source path is not a valid directory: {source}")
        # check() returns the process exit code (0 clean, 1 drift).
        sys.exit(check(source))
    if source is None:
        _fail("--source is required for a sync run")
    if not source.is_dir():
        _fail(f"source path is not a valid directory: {source}")
    # The bool return is informational: a no-op sync (False) is still success.
    sync(source, force=args.force)
    sys.exit(0)


if __name__ == "__main__":
    main()
