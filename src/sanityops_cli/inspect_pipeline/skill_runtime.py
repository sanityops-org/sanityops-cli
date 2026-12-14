"""Runtime for the vendored inspect skills.

Vendored skills live inside the wheel (``src/sanityops_cli/skills/``). They must
be materialized to a real filesystem directory before ``SkillManager`` can scan
them (PyInstaller/zipimport have no scannable paths), then wired into a
``ToolRegistry`` via ``SkillTool`` for on-demand lazy loading by the agents.

**Coupling warning.** ``_rewrite_inspect_skill_for_cli`` adapts the standalone
``sanityops-inspect-only`` skill to the CLI pipeline with exact-string and
regex replacements, so it is coupled to the vendored skill's wording. When
``scripts/sync_skills.py`` refreshes the vendored content, run the tests:
``_replace_expected`` / ``_sub_expected`` log a warning for any pattern that
no longer matches, and
``tests/unit/inspect_pipeline/test_skill_runtime.py::TestRewriteDriftDetection``
fails when the current skill stops matching every guarded pattern."""

from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import shutil
import tempfile
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from importlib import resources
from pathlib import Path

from sanityops_agent.managers.skill import SkillManager
from sanityops_agent.tools.base import ToolResult
from sanityops_agent.tools.builtins.skill import SkillTool
from sanityops_agent.tools.registry import ToolRegistry

logger = logging.getLogger(__name__)

EXPECTED_SKILLS = ("sanityops-inspect-only", "sanityops-extract-only")
#: Rule-asset directories the inspect skill may carry (v5: checklists/packages;
#: pre-v5: references). At least one must exist.
ASSET_DIRS = ("checklists", "packages", "references")


def default_cache_root() -> Path:
    """Root of the content-keyed skill cache.

    Entries are keyed by content hash, so a skill update writes a new
    directory and the old one is never reused. Old entries are harmless and
    can be deleted at any time (``rm -rf ~/.cache/sanityops-cli/skills``);
    materialization recreates the current entry on the next run.
    """
    override = os.environ.get("SANITYOPS_SKILL_CACHE")
    if override:
        return Path(override)
    return Path.home() / ".cache" / "sanityops-cli" / "skills"


@contextmanager
def _packaged_skills_context() -> Iterator[Path]:
    """Yield the packaged ``skills/`` directory, keeping temp extraction alive.

    The yielded path is guaranteed to exist only inside the ``with`` block: for
    zipped or PyInstaller installs it points into a temporary extraction that
    is removed when the context exits, while the source-tree fallback is
    stable. If a caller needs the path afterwards, copy it before leaving the
    block.
    """
    with ExitStack() as stack:
        path: Path | None = None
        try:
            traversable = resources.files("sanityops_cli").joinpath("skills")
            if traversable.is_dir():
                path = stack.enter_context(resources.as_file(traversable))
        except (
            ModuleNotFoundError,
            FileNotFoundError,
            NotADirectoryError,
            IsADirectoryError,
        ):
            # NotADirectoryError is a defensive catch for filesystem importers.
            # IsADirectoryError is raised by resources.as_file(): Python < 3.12
            # cannot extract a directory traversable. Fall back to the source
            # tree when it exists.
            path = None

        if path is None:
            fallback = Path(__file__).resolve().parent.parent / "skills"
            if not fallback.is_dir():
                raise FileNotFoundError("vendored skills directory not found in package")
            path = fallback

        yield path


def packaged_skills_dir() -> Path:
    """Filesystem path of the packaged ``skills/`` directory when already on disk.

    Zipped/PyInstaller installs have no stable on-disk path here; use
    ``materialize_skills()``, which keeps the resource extraction alive while
    copying. Extracting a packaged skills directory requires Python 3.12+.
    """
    try:
        ref = resources.files("sanityops_cli").joinpath("skills")
        if isinstance(ref, Path) and ref.is_dir():
            return ref
    except (ModuleNotFoundError, FileNotFoundError):
        pass
    fallback = Path(__file__).resolve().parent.parent / "skills"
    if fallback.is_dir():
        return fallback
    raise FileNotFoundError(
        "vendored skills directory not found in package; "
        "use materialize_skills() for zipped installs"
    )


def dir_hash(directory: Path) -> str:
    """Stable content hash over all files in a directory (sorted relative paths)."""
    entries: list[str] = []
    for path in sorted(directory.rglob("*")):
        if path.is_file():
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            entries.append(f"{path.relative_to(directory)}:{digest}")
    return hashlib.sha256("\n".join(entries).encode()).hexdigest()


def _materialize_from_dir(src: Path, cache_root: Path | None = None) -> Path:
    root = cache_root if cache_root is not None else default_cache_root()
    key = dir_hash(src)[:12]
    target = root / key

    if (target / "VERSION.json").is_file() and dir_hash(target) == dir_hash(src):
        return target

    root.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=f".skills-{key}-", dir=root))
    try:
        shutil.copytree(src, staging / "content")
        final = root / f".skills-{key}-final"
        if final.exists():
            shutil.rmtree(final)
        (staging / "content").rename(final)
        staging.rmdir()
        if target.exists():
            shutil.rmtree(target)
        final.rename(target)
    except BaseException:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)
        raise
    return target


def materialize_skills(source: Path | None = None, cache_root: Path | None = None) -> Path:
    """Copy the packaged skills to a content-keyed cache directory and return it.

    Keyed by content hash so upgrades invalidate automatically; identical
    content reuses the existing directory (idempotent, safe across runs).
    """
    if source is not None:
        return _materialize_from_dir(source, cache_root=cache_root)
    with _packaged_skills_context() as src:
        return _materialize_from_dir(src, cache_root=cache_root)


def validate_vendor(skills_dir: Path) -> list[str]:
    """Cross-check vendored skills against VERSION.json; returns warnings."""
    warnings: list[str] = []
    version_file = skills_dir / "VERSION.json"
    if not version_file.is_file():
        return [f"VERSION.json missing under {skills_dir}"]

    try:
        manifest = json.loads(version_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"VERSION.json unreadable: {exc}"]

    items = manifest.get("items", {})

    for skill_name in EXPECTED_SKILLS:
        skill_md = skills_dir / skill_name / "SKILL.md"
        if not skill_md.is_file():
            warnings.append(f"skill '{skill_name}' missing")
            continue
        recorded = items.get(skill_name, {})
        recorded_version = recorded.get("version")
        if recorded_version and recorded.get("type") == "synced":
            frontmatter_version = _frontmatter_version(skill_md)
            if frontmatter_version and frontmatter_version != recorded_version:
                warnings.append(
                    f"skill '{skill_name}' frontmatter version {frontmatter_version} "
                    f"!= VERSION.json {recorded_version}"
                )

    if not any((skills_dir / "sanityops-inspect-only" / name).is_dir() for name in ASSET_DIRS):
        warnings.append(
            "inspect skill has no rule assets (looked for: " + ", ".join(ASSET_DIRS) + ")"
        )
    return warnings


def _frontmatter_version(skill_md: Path) -> str | None:
    for line in skill_md.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("version:"):
            return stripped.split(":", 1)[1].strip().strip('"')
        if stripped and not stripped.startswith("---") and ":" not in stripped:
            break  # frontmatter ended
    return None


class CliSkillTool(SkillTool):
    """SkillTool whose load hint points at ``read`` instead of bash.

    The framework hint suggests ``cat``/``rg``/``python``/``find``; the CLI
    registers none of those, so loaded skills would point the agent at tools
    it does not have. Only the hint is rewritten — the skill body follows it.
    """

    name = "skill"
    description = (
        "Navigate skills: list available skills and load skill documents "
        "(use the read tool with absolute paths to read reference files)"
    )

    async def _load(self, manager, kwargs: dict):  # noqa: ANN001 - matches parent
        name = kwargs.get("name")
        if not name:
            return ToolResult(
                content="Error: name is required for load operation",
                success=False,
                error="name is required for load operation",
            )
        text = manager.load_full_text_with_path_hint(name)
        if text is None:
            return ToolResult(
                content=f"Error: skill '{name}' not found",
                success=False,
                error=f"Skill not found: {name}",
            )
        return ToolResult(content=_rewrite_skill_for_cli(name, text))


_CLI_BANNER_SECTION = """## 0. Startup banner (CLI-managed)

The `sanityops-cli` pipeline prints its own run header and provenance table
through the `header` report section. Do not print a startup banner, product
name or version line, and do not add emoji before the report: emit the CLI
report sections instead."""


_CLI_REPORT_SECTION = """### 2.5 Deliver the report through `write_report`

This skill runs inside the `sanityops-cli` inspection agent. The CLI Contract
Appendix in the system prompt defines the report: the section vocabulary
(`header`, `exec_summary`, `glossary`, `input_notes`, stages `A`–`G`,
`status_board`, `self_verification`), the findings object schema, the call
order, and the delivery rules. Those override the standalone report template
of earlier skill revisions: do not write `report.md`, do not create files, and
do not emit the skill's own Summary/Findings template.

Map the inspection onto the CLI stages: stage A carries the single-artifact
results (one domain per artifact type), stage B the cross-artifact results,
stage D the permission results, stage E the explicit-risk results, and stage G
the self-verification statement. Fold PASS/N/A presentation per the appendix.

Before finishing, still apply the rule-level exit checks to every delivered
finding:

1. the `rule_id` exists in the loaded `checklists/*.md` (no fabricated ID);
2. the finding matches that rule's definition (no misattribution);
3. the severity matches the current L column or a recorded escalation;
4. no duplicate (same rule_id, object, location and fact);
5. each finding names exactly one artifact — split any finding that names
   several objects into one per artifact (Stage B relationship findings name
   both sides of the relationship instead).

Validation reads only the loaded checklists and the report itself; it does not
re-read the artifact or re-run the phases.

## 3. Retired stages in the CLI pipeline

The CLI report keeps its historical stage letters for continuity. Two stages
have no rule asset in the components this pipeline loads:

- **Stage C (permission admission):** v5 removed the Gate-0 admission check;
  the permission checklists carry no `G0-*` items.
- **Stage F (impact outlook):** impact mapping is now the optional
  `sanityops-relevance-only` component (v5.2), offered after the report and run
  only on user confirmation. This pipeline does not run it, so Stage F stays
  Not Executed.

Write one part for each saying it is Not Executed and why. Do not invent
Gate-0 items or impact mappings from memory."""


_CLI_OVERRIDE_NOTE = """

---

## CLI runtime override (sanityops-cli)

This skill is loaded inside the `sanityops-cli` inspect pipeline. Where the
standalone-skill framing above conflicts with the CLI Contract Appendix in the
system prompt, the appendix wins: the report is delivered through the CLI's
`write_report` tool, the CLI supplies the provenance header, and the CLI's
stage vocabulary replaces this skill's own report template.
"""


def _rewrite_skill_for_cli(name: str, text: str) -> str:
    """Adapt skill load text for the CLI runtime without mutating vendored files."""
    rewritten = _rewrite_hint_for_cli(text)
    if name == "sanityops-inspect-only":
        rewritten = _rewrite_inspect_skill_for_cli(rewritten) + _CLI_OVERRIDE_NOTE
    elif name == "sanityops-extract-only":
        rewritten = _rewrite_extract_skill_for_cli(rewritten)
    return rewritten


def _warn_missing_pattern(label: str, pattern: str) -> None:
    """Log a missing rewrite pattern with a bounded snippet for debugging."""
    snippet = pattern if len(pattern) <= 120 else pattern[:117] + "..."
    logger.warning(
        "Skill rewrite pattern not found (%s; pattern=%r); the vendored skill may have changed",
        label,
        snippet,
    )


def _replace_expected(text: str, old: str, new: str, label: str) -> str:
    """Replace an expected standalone phrase.

    The runtime logs a warning and keeps the original text when the pattern is
    missing, so a wording change does not crash an installed CLI. CI enforces
    the hard failure through ``TestRewriteDriftDetection``.
    """
    if old not in text:
        _warn_missing_pattern(label, old)
        return text
    return text.replace(old, new)


def _sub_expected(text: str, pattern: str, repl: str, label: str) -> str:
    """Regex variant of ``_replace_expected`` (same warn-and-continue contract)."""
    rewritten, count = re.subn(pattern, repl, text)
    if count == 0:
        _warn_missing_pattern(label, pattern)
    return rewritten


def _rewrite_inspect_skill_for_cli(text: str) -> str:
    """Adapt the upstream inspect component to the CLI inspection pipeline.

    The vendored document is written as an internal component of the upstream
    ``sanityops-inspector`` wrapper. Inside the CLI it is executed by the
    inspection agent, so the wrapper framing, the standalone banner, and the
    report template/delivery rules are replaced with the CLI contract. The
    inspection method (staged loading, Phase S, Phase M, merge) is left
    untouched.
    """
    # The frontmatter description is surfaced in the skill manifest; drop the
    # "not a standalone skill" framing so the agent does not read it as a
    # reason not to load the component the CLI appendix mandates.
    text = _replace_expected(
        text,
        "Internal inspection component of sanityops-inspector. Consume the "
        "wrapper's IR and run sequential semantic discovery and per-rule "
        "verdicts, then write one report. Not a standalone skill and never an "
        "alternative entry point.",
        "Inspection rules for sanityops-cli: run sequential semantic discovery "
        "and per-rule verdicts over the extraction IR and deliver the report "
        "through the CLI report contract.",
        "inspect description",
    )
    text = _replace_expected(
        text,
        "Input: ONLY the IR produced by the wrapper's `sanityops-extract-only` "
        "component — never a raw artifact.",
        "Input: ONLY the IR produced by the CLI's extraction stage — never a "
        "raw artifact.",
        "inspect input line",
    )
    text = _replace_expected(
        text,
        "writes no intermediate candidate files, and by default delivers only "
        "`report.md`.**",
        "writes no intermediate candidate files, and delivers only the CLI "
        "report assembled through `write_report`.**",
        "operating boundary",
    )
    text = _replace_expected(
        text,
        "5. Write report.md once",
        "5. Deliver the report through `write_report` (see 2.5)",
        "protocol delivery step",
    )
    # The banner section runs from its heading to the next section.
    text = _sub_expected(
        text,
        r"## 0\. Startup banner[\s\S]*?(?=\n## 1\. Inspection assets)",
        _CLI_BANNER_SECTION,
        "startup banner",
    )
    # §2.5 and §3 (report template + delivery rules) are superseded by the CLI
    # contract; §4 (do not fall back to the heavy flow) still applies.
    text = _sub_expected(
        text,
        r"### 2\.5 Write the report once[\s\S]*?(?=\n## 4\. Do not fall back to the heavy flow)",
        _CLI_REPORT_SECTION,
        "report template",
    )
    return text


def _rewrite_extract_skill_for_cli(text: str) -> str:
    """Adapt the upstream extract component to the CLI extraction stage."""
    return _replace_expected(
        text,
        "Internal extraction component of sanityops-inspector. Find, segment "
        "and extract logic artifacts into a two-layer IR. Loaded by the wrapper "
        "before inspection; not a standalone skill and never runs inspection "
        "itself.",
        "Extraction rules for sanityops-cli: find, segment and extract logic "
        "artifacts into a two-layer IR before the inspection stage.",
        "extract description",
    )


def _rewrite_hint_for_cli(text: str) -> str:
    out: list[str] = []
    for line in text.splitlines(keepends=True):
        if line.startswith("- Read files: `cat "):
            # The framework hint hardcodes a pre-v5 ``references/xxx.md`` path.
            # Keep the absolute skill directory but point at a real file and
            # name the v5 asset directories.
            rest = line[len("- Read files: `cat ") :].rstrip("\n").rstrip("`")
            skill_dir = rest.split("/references/", 1)[0]
            out.append(
                f"- Read files: use the read tool on an absolute path under `{skill_dir}`"
                " (e.g. `SKILL.md`, `packages/*.package.md`, `checklists/*.md`)\n"
            )
        elif line.startswith("- Search content: `rg "):
            out.append(
                "- Search content: read the relevant file under the skill's"
                " asset directories with the read tool\n"
            )
        elif line.startswith("- Execute scripts: `python "):
            out.append("- Scripts: this CLI does not execute skill scripts\n")
        elif line.startswith("- List structure: `find "):
            out.append(
                "- List structure: every file under the skill directory can be"
                " read directly with the read tool using its absolute path\n"
            )
        else:
            out.append(line)
    return "".join(out)


def attach_skill_tools(registry: ToolRegistry, skills_dir: Path) -> SkillManager:
    """Scan ``skills_dir`` and wire SkillManager + SkillTool into ``registry``."""
    manager = SkillManager(skills_dir=str(skills_dir))
    found = {s["name"] for s in manager.describe_available()}
    missing = [name for name in EXPECTED_SKILLS if name not in found]
    if missing:
        logger.warning("skills not found after materialization: %s", missing)
    registry.context.set("skill_manager", manager)
    registry.register(CliSkillTool())
    return manager
