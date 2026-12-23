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

EXPECTED_SKILLS = (
    "sanityops-inspect-only",
    "sanityops-extract-only",
    "sanityops-relevance-only",
)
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
    if not (skills_dir / "sanityops-relevance-only" / "references" / "relevance-map.md").is_file():
        warnings.append("relevance skill has no references/relevance-map.md")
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

    def __init__(self, context=None, *, impact_mapping: bool = True):  # noqa: ANN001
        super().__init__(context)
        self.impact_mapping = impact_mapping

    async def _load(self, manager, kwargs: dict):  # noqa: ANN001 - matches parent
        name = kwargs.get("name")
        if not name:
            return ToolResult(
                content="Error: name is required for load operation",
                success=False,
                error="name is required for load operation",
            )
        if name == "sanityops-relevance-only" and not self.impact_mapping:
            # Config is the confirmation channel: do not let the agent start
            # Stage F when impact_mapping is false/absent.
            return ToolResult(
                content=(
                    "Error: the optional sanityops-relevance-only component is "
                    "disabled. Stage F runs only when inspect_config.yaml sets "
                    "impact_mapping: true."
                ),
                success=False,
                error="impact mapping disabled",
            )
        text = manager.load_full_text_with_path_hint(name)
        if text is None:
            return ToolResult(
                content=f"Error: skill '{name}' not found",
                success=False,
                error=f"Skill not found: {name}",
            )
        return ToolResult(
            content=_rewrite_skill_for_cli(
                name, text, impact_mapping=self.impact_mapping
            )
        )


_CLI_BANNER_SECTION = """## 0. Startup banner (CLI-managed)

The `sanityops-cli` pipeline prints its own run header and provenance table
through the `header` report section. Do not print a startup banner, product
name or version line, and do not add emoji before the report: emit the CLI
report sections instead."""


_CLI_REPORT_SECTION = """### 2.6 Deliver the report through `write_report`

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

## 3. Retired stages and the optional impact stage

The CLI report keeps its historical stage letters for continuity.

- **Stage C (permission admission):** v5 removed the Gate-0 admission check;
  the permission checklists carry no `G0-*` items.
{stage_f_directive}

Write one part for each stage whose state needs explaining. Do not invent
Gate-0 items or impact mappings from memory."""

_CLI_STAGE_F_DISABLED = """- **Stage F (impact outlook):** impact mapping is the optional
  `sanityops-relevance-only` component (v5.2), offered after the report and run
  only on user confirmation. This pipeline does not run it because
  `impact_mapping` is not enabled, so Stage F stays Not Executed."""

_CLI_STAGE_F_ENABLED = """- **Stage F (impact outlook):** run it. `impact_mapping: true` in
  `inspect_config.yaml` is the user's confirmation, so do not ask the user
  again. After stages A–E and before the summary sections, call
  `skill(operation="load", name="sanityops-relevance-only")`, follow it to map
  the graded findings you already emitted, and deliver the impact outlook
  through `write_report` section `F`. Stage F adds no structured findings to
  the `findings` array."""


def _cli_report_section(*, impact_mapping: bool) -> str:
    """Render §2.6/§3 of the inspect skill for the current config state."""
    directive = _CLI_STAGE_F_ENABLED if impact_mapping else _CLI_STAGE_F_DISABLED
    return _CLI_REPORT_SECTION.replace("{stage_f_directive}", directive)


_CLI_OVERRIDE_NOTE = """

---

## CLI runtime override (sanityops-cli)

This skill is loaded inside the `sanityops-cli` inspect pipeline. Where the
standalone-skill framing above conflicts with the CLI Contract Appendix in the
system prompt, the appendix wins: the report is delivered through the CLI's
`write_report` tool, the CLI supplies the provenance header, and the CLI's
stage vocabulary replaces this skill's own report template.
"""


def _rewrite_skill_for_cli(
    name: str, text: str, *, impact_mapping: bool = True
) -> str:
    """Adapt skill load text for the CLI runtime without mutating vendored files."""
    rewritten = _rewrite_hint_for_cli(text)
    if name == "sanityops-inspect-only":
        rewritten = (
            _rewrite_inspect_skill_for_cli(rewritten, impact_mapping=impact_mapping)
            + _CLI_OVERRIDE_NOTE
        )
    elif name == "sanityops-extract-only":
        rewritten = _rewrite_extract_skill_for_cli(rewritten)
    elif name == "sanityops-relevance-only":
        rewritten = _rewrite_relevance_skill_for_cli(rewritten)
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


def _rewrite_inspect_skill_for_cli(text: str, *, impact_mapping: bool = True) -> str:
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
        "Input: ONLY the valid IR produced by the wrapper's "
        "`sanityops-extract-only` component — never a raw artifact.",
        "Input: ONLY the valid IR produced by the CLI's extraction stage — never "
        "a raw artifact.",
        "inspect input line",
    )
    text = _replace_expected(
        text,
        "writes no intermediate candidate files, and by default delivers only "
        "`report.md`. All judgments are based on readable source text, "
        "declarations and supplied evidence.**",
        "writes no intermediate candidate files, and delivers only the CLI "
        "report assembled through `write_report`. All judgments are based on "
        "readable source text, declarations and supplied evidence.**",
        "operating boundary",
    )
    text = _replace_expected(
        text,
        "6. Write report.md once",
        "6. Deliver the report through `write_report` (see 2.6)",
        "protocol delivery step",
    )
    # The banner section runs from its heading to the next section.
    text = _sub_expected(
        text,
        r"## 0\. Startup banner[\s\S]*?(?=\n## 1\. Inspection assets)",
        _CLI_BANNER_SECTION,
        "startup banner",
    )
    # §2.6 and §3 (report template + delivery rules) are superseded by the CLI
    # contract; §4 (do not fall back to the heavy flow) still applies. Stage F
    # stays conditional on the config confirmation.
    text = _sub_expected(
        text,
        r"### 2\.6 Write the report once[\s\S]*?(?=\n## 4\. Do not fall back to the heavy flow)",
        _cli_report_section(impact_mapping=impact_mapping),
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


_CLI_RELEVANCE_LOAD = """### 2.1 Load

Read `references/relevance-map.md` once and keep it hot. The graded findings
are already in this run's context: use the `findings` already delivered through
`write_report` in stages A/B/D/E — each finding's `artifact` identifies its
Object — together with the `Object`, `Problem`, `Location` and `Original text`
lines of their Markdown parts (the inspect report template emits a separate
`- Object:` line before `- Location:`). The inspection report's graded findings
are the only input; do not read the inspected artifacts or the IR again, and
do not create a planning file."""


_CLI_RELEVANCE_PARSE = """### 2.2 Parse

Use only the graded findings already emitted in stages A/B/D/E. A finding with
`severity` P0/P1/P2 is one mapping unit (one card for a Strong finding, one
table row otherwise). For each unit use `id` as `rule_id`, `severity`,
`description` as the short name, the Object from the finding's `artifact`
(equivalently the `- Object:` line when present), and the
`Problem` / `Location` / `Original text` lines from the report part.

Do not map pending, ungraded, gate / baseline / change-check / Explicit
findings, or anything not emitted with a P0/P1/P2 grade."""


_CLI_RELEVANCE_DELIVERY = """### 2.5 Deliver section F through `write_report`

This component runs inside the `sanityops-cli` inspection agent, in the same
context as the report. Deliver the impact outlook as stage `F` content through
`write_report`; do not write `impact-report.md` or any other file. One part
≤ ~6000 chars; use several `F` parts for a long outlook. Always pass
`findings: []` — the impact outlook adds no structured findings.

Keep the Stage F content in this shape (omit empty sections). The Impact Card
and the other-findings table use exactly the fragment shapes defined in
`references/relevance-map.md` §8 and §8.1 — do not invent an alternative card
or table layout:

```markdown
## Impact outlook

- Mapped findings: <n> — Strong <s>, Medium <m>, Conditional <c>
- Mapping scope: <domains actually mapped>
- Not run: Risk Implicit and runtime Quality; external compensating controls
  were not examined.

| Domain | Strong (cards) | Medium | Conditional | Mapped |
|---|---:|---:|---:|---:|
| <one row per defect prefix actually mapped> | <c> | <c> | <c> | <c> |
| Total | <s> | <m> | <c> | <n> |

<for each Strong finding: the `references/relevance-map.md` §8 Impact Card
fragment, verbatim in shape — heading, Static Discovery, Potential Security
Associations, Recommended Validation, Potential Quality Associations,
Remediation and Regression>

<for Medium / Conditional findings: the §8.1 terminology table when codes are
in use, then the §8.1 other-findings table, one row per finding>

### Unmapped findings
- <rule_id>: <reason>
```

Only Strong findings get impact cards; Medium and Conditional stay as table
rows. Use candidate wording ("candidate / may / needs verification") and keep
the P0/P1/P2 unchanged.

## 4. Exit validation (final filter)

Before delivering Stage F, verify against the loaded mapping table and the
findings already emitted; do not re-read the source artifacts or re-run
inspection:

1. every card or row's `rule_id` exists in an emitted graded finding with the
   same severity, and hits `references/relevance-map.md` §4 (or is a documented
   group-level `QD-PM` hit); unmapped IDs go only to "Unmapped findings";
2. every association line carries candidate wording and no forbidden causal
   wording ("will cause / guarantees / proves / has been attacked / is caused
   by");
3. no card or row mixes Strength with severity; the P0/P1/P2 is unchanged;
4. no EX code (`NL-*` / `NR-*`) and no defect-chain ID (`SC-*` / `QC-TA-*` /
   `QC-RA-*`) appears in any card or row;
5. Risk Implicit and runtime Quality are declared not run once in the Stage F
   preamble; no card or row repeats it or asserts compensating controls are
   missing;
6. the summary counts match the actual cards, rows and mapped findings;
7. Stage F content is delivered only through `write_report` parts — no
   `impact-report.md`, findings files or timing logs."""


def _rewrite_relevance_skill_for_cli(text: str) -> str:
    """Adapt the upstream relevance component to the CLI Stage F contract.

    The vendored document is an internal component of the upstream wrapper and
    consumes a standalone ``report.md``. Inside the CLI it runs in the same
    context as the inspection agent after stages A–E, and delivers its content
    through ``write_report`` section ``F`` instead of writing a file.
    """
    text = _replace_expected(
        text,
        "Internal impact-mapping component of sanityops-inspector. Consume the "
        "wrapper's report.md and output candidate Impact Cards per defect. Not a "
        "standalone skill; run only after explicit user confirmation.",
        "Impact-mapping rules for sanityops-cli Stage F: map the graded findings "
        "already delivered in this inspection run to candidate Impact Cards. The "
        "CLI runs this component only when `impact_mapping: true` confirms it.",
        "relevance description",
    )
    text = _replace_expected(
        text,
        "Input: the `report.md` produced by `sanityops-inspect-only` (v5 report "
        "contract). A single run handles one report.",
        "Input: the graded findings already delivered through `write_report` in "
        "this CLI inspection run (stages A/B/D/E). A single run handles one "
        "inspection report.",
        "relevance input line",
    )
    text = _replace_expected(
        text,
        "writes no intermediate candidate files, and by default delivers only "
        "`impact-report.md`.**",
        "writes no intermediate candidate files, and delivers only Stage F of "
        "the CLI report through `write_report`.**",
        "relevance operating boundary",
    )
    text = _replace_expected(
        text,
        "1. Load: read report.md and references/relevance-map.md once each, then reuse.\n"
        '2. Parse: extract the graded findings from "## Findings".\n'
        "3. Look up: map each rule_id via §4; attach FM (§5) and RAG (§6) candidate groups.\n"
        "4. Fill cards: one Impact Card per finding, candidate wording only.\n"
        "5. Write impact-report.md once.",
        "1. Load: read `references/relevance-map.md` once, then reuse; the graded\n"
        "   findings are already in context.\n"
        "2. Parse: collect the graded findings already delivered through `write_report`.\n"
        "3. Look up: map each rule_id via §4; attach FM (§5) and RAG (§6) candidate groups.\n"
        "4. Fill cards: one Impact Card per finding, candidate wording only.\n"
        "5. Deliver Stage F through `write_report` (see 2.5).",
        "relevance protocol",
    )
    # The banner section runs from its heading to the next section.
    text = _sub_expected(
        text,
        r"## 0\. Startup banner[\s\S]*?(?=\n## 1\. Mapping assets)",
        _CLI_BANNER_SECTION,
        "relevance startup banner",
    )
    # §2.1 and §2.2 describe a standalone report file or IR input; the CLI has
    # neither — the report parts are already in context.
    text = _sub_expected(
        text,
        r"### 2\.1 Load[\s\S]*?(?=\n### 2\.2 Parse)",
        _CLI_RELEVANCE_LOAD,
        "relevance load section",
    )
    text = _sub_expected(
        text,
        r"### 2\.2 Parse[\s\S]*?(?=\n### 2\.3 Look up)",
        _CLI_RELEVANCE_PARSE,
        "relevance parse section",
    )
    # §2.4 refers to the standalone report body and its Notice section; retarget
    # the wording to Stage F of the CLI report.
    text = _replace_expected(
        text,
        "The report body uses a mixed format (§3): **Strong** findings are "
        "expanded into one Impact Card each, and **Medium / Conditional** "
        "findings are kept as one table row each in \"Other findings\".",
        "Stage F uses a mixed format: **Strong** findings are expanded into one "
        "Impact Card each, and **Medium / Conditional** findings are kept as one "
        "table row each under \"Other findings\".",
        "relevance mixed format",
    )
    text = _replace_expected(
        text,
        "**Not run.** The statements that Risk Implicit and runtime Quality were "
        "not run, and that external compensating controls were not examined, are "
        "declared once in `## Notice & limitations`; a card or table row must not "
        "repeat them and must not assume external compensating controls are "
        "missing.",
        "**Not run.** Risk Implicit and runtime Quality were not run, and external "
        "compensating controls were not examined. State this once in the Stage F "
        "preamble; a card or table row must not repeat it and must not assume "
        "external compensating controls are missing.",
        "relevance not-run rule",
    )
    # §2.5, §3 (standalone template) and §4 (standalone structure validation)
    # are replaced by the CLI delivery contract; §5 still applies.
    text = _sub_expected(
        text,
        r"### 2\.5 Write the report once[\s\S]*?(?=\n## 5\. Do not fall back to a heavy flow)",
        _CLI_RELEVANCE_DELIVERY,
        "relevance report template",
    )
    return text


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
                " (e.g. `SKILL.md`, `packages/*.package.md`, `checklists/*.md`,"
                " `references/*.md`)\n"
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


def attach_skill_tools(
    registry: ToolRegistry, skills_dir: Path, *, impact_mapping: bool = True
) -> SkillManager:
    """Scan ``skills_dir`` and wire SkillManager + SkillTool into ``registry``."""
    manager = SkillManager(skills_dir=str(skills_dir))
    found = {s["name"] for s in manager.describe_available()}
    missing = [name for name in EXPECTED_SKILLS if name not in found]
    if missing:
        logger.warning("skills not found after materialization: %s", missing)
    registry.context.set("skill_manager", manager)
    registry.register(CliSkillTool(impact_mapping=impact_mapping))
    return manager
