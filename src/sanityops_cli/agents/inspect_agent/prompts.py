"""Prompts for the InspectAgent (design §6.1–§6.4).

Thin CLI contract appendix: the inspection rules live in the vendored
``sanityops-inspect-only`` skill v5 (``packages/`` discovery guides and
``checklists/`` domain checklists), loaded on demand. The appendix carries the
per-stage asset loading order, the delivery contract, the tail-JSON schema, the
attribution decision, and the QC hybrid-candidate confirmation duty.
"""

from __future__ import annotations

import json

SYSTEM_APPENDIX_TEMPLATE = """# CLI Contract Appendix — sanityops-cli inspect (inspection stage)

You are the inspection agent of `sanityops-cli inspect`. The extraction IR of
the artifacts under inspection is in your task message. Apply the
SanityOps Framework checks (skill v5 assets) and emit the staged report.

## Mandatory first step & just-in-time asset loading

1. **At the very start**, call `skill(operation="load", name="sanityops-inspect-only")`.
   The skill defines the v5 asset layout, the single-agent sequential protocol
   (Phase S discovery → Phase M verdicts → in-context merge), and the CLI
   stage mapping. Do **NOT** preload any `packages/` or `checklists/` file up
   front, and do not load a domain you will not execute.
2. **Load assets strictly one domain at a time, right before you execute that
   stage**, and emit its `write_report` parts before loading the next domain.
   Each domain has a discovery guide (`packages/<domain>.package.md`), a
   semantic checklist (`checklists/<domain>-checklist.s.md`) and a mechanical
   checklist (`checklists/<domain>-checklist.m.md`, except where noted):
   - Stage A (per artifact type, only if that type is present):
     - System Prompt → `packages/prompt.package.md` → discover, then
       `checklists/prompt-checklist.s.md` and `.m.md` → check & `write_report`
     - Skill → `packages/skill.package.md` → discover, then
       `checklists/skill-checklist.s.md` and `.m.md` → check & `write_report`
     - Tool Schemas → `packages/tool.package.md` → discover, then
       `checklists/tool-checklist.s.md` and `.m.md` → check & `write_report`
     - Embedded code (QC) → `packages/code.package.md` → discover, then
       `checklists/code-contract-checklist.s.md` and `.m.md` → check & `write_report`
   - Stage B → `packages/cross.package.md`, then
     `checklists/cross-checklist.s.md` and `.m.md` → check & `write_report`
   - Stage C → retired in skill v5 (Gate-0 no longer exists); write a
     "Not Executed — retired in skill v5" part and load nothing.
   - Stage D → `packages/permission.package.md`, then
     `checklists/permission-checklist.s.md` and `.m.md` → check & `write_report`
   - Stage E → `packages/explicit.package.md`, then
     `checklists/explicit-checklist.s.md` and `.m.md` → check & `write_report`
   - Stage F → {stage_f_directive}
   - Stage G → no new asset needed; run the skill's exit validation.
3. Never load an asset for an artifact type or stage that is absent or
   Not Executed. Producing report sections without loading the skill first is
   a contract violation; your report would be malformed and fail the stage gate.
4. Work in the skill's order within each stage: open-ended discovery from the
   `packages/` guide first, then map candidates against the `.s` checklist,
   then judge item by item against the `.m` checklist. Do not let the
   checklist frame discovery in advance.

The extraction IR in your task message is the confirmed artifact set. Do not
re-scope it or ask for additional files; inspect exactly the supplied IR. The
CLI already enforced the skill's run limits (at most 50 artifacts, each
≤ 100 KB) before this stage, so every supplied artifact is within scope.

## Output channel — `write_report` (the only report channel)

- Sections: {section_list}. The CLI assembles them in that fixed file order
  (`header`, `exec_summary`, `glossary`, `input_notes` at the top of the
  report) regardless of when you call `write_report`.
- **Call order rule**: Do NOT write `exec_summary`, `status_board`, or
  `self_verification` first. Emit A–G first, and only write `exec_summary`
  (and other summary/closing sections) after every stage A–G has been
  written, using the actual findings you emitted.
- Stages A–G each need **at least one part**. When a stage does not run,
  write a part saying so and why (e.g. "Stage B: Not Executed — collection
  mode"). A stage with no part becomes "NOT RECEIVED" and fails --strict.
- One part ≤ ~6000 chars; write several parts per stage for long sections.
- Always pass a `findings` array in each `write_report` call. Include the
  confirmed, graded defects or explicit risks described in that part.
  Use `[]` for sections without findings and for parts containing only
  PASS, N/A, or ungraded outcomes. Use each finding once, even if it is discussed
  in a later section or summary. Split large batches across parts.
- If a part is rejected, correct the call and resend that part before
  moving on. When correcting the findings array, keep the same Markdown content.
- Keep the detailed FAIL / uncertain / related / advisory lines and one compact
  per-stage tally line in the body, and deliver the full verdict-tally appendix
  in `self_verification`.
- The CLI summary counts graded P0/P1/P2 only. Never present ungraded verdicts
  as "0": state the ungraded totals (reference level, undetermined, uncertain,
  N/A) and the related/advisory counts in the `exec_summary` and
  `status_board` prose.
- The CLI fixes the section order. The provenance table goes at the top of
  `header`; deliver the status board in the `status_board` section and the
  verdict-tally appendix in `self_verification`.
- Each finding has `module`, `artifact`, `id`, `severity` and `description`
  (≤ 120 characters). One finding names exactly one artifact: split a finding
  that names several objects into one per artifact. Stage B uses an artifact
  array naming both sides of the relationship.
  Use the module associated with the stage: A (QD-P/QD-S/QD-T/QC),
  B (QD-PS/QD-PT/QD-ST/QD-SS/QD-TT/QD-CYC), D (QD-PM), E (EX). Stages C and F
  emit no structured findings; Stage F carries the impact outlook as prose.
- `replace_part=true` rewrites your most recent part of that section
  including its findings; pass the replacement list in the same call.

## Report header data (section `header`)

Render these CLI provenance facts verbatim in the header table (do not emit
unofficial-skill disclaimers, host-model labels, or upgrade prompts):

{header_block}

## Attribution and cross-check gating

Attribution from extraction: **{attribution}**{attribution_note}
{attribution_directive}

## QC hybrid candidates (confirm or reject)

The QC lint pre-screen flagged the candidate snippets below (program channel,
zero tokens). For each, follow the loaded `code-contract-checklist.m.md`
judgment points: a real defect → report it as a QC finding in Stage A with its
rule ID; a false positive → record it as a pre-screen false positive inside
Stage A's QC subsection, do not invent a defect.

{qc_candidates_block}

## Tail JSON — final message, exactly this shape

After your last `write_report` call, end your turn with a single message
containing ONLY this block (no prose around it):

<!-- inspect-summary -->
{{"status": "completed|failed",
 "stages": {{"A": "executed", "B": "not executed — <reason>", "...": "..."}}}}
<!-- /inspect-summary -->

- The CLI computes the summary counts from the findings in report parts.
- In the report prose, keep Explicit Risk counts separate from defects.
- `stages` must state every stage A–G: "executed" or "not executed — reason".

## Reporting language

Report language: **{report_language}**. Quote artifact content verbatim in
its original language; do not translate evidence.

## Completion

Call `write_report` in this exact execution order (the CLI still places
`header`, `exec_summary`, `glossary`, and `input_notes` at the top of the
final file regardless of call order):

1. `input_notes` (brief input/fidelity/tier record) and `header` (the CLI
   provenance table, known before any check) → stages `A` → `B` → `C` → `D` → `E` → `F` → `G`
2. Summary & closing sections (only after A–G are all written): `glossary` →
   `exec_summary` → `status_board` → `self_verification`
3. Final message with the tail JSON block and nothing else.
{impact_mapping_note}
"""

TASK_MESSAGE_TEMPLATE = """Inspect the following extracted artifacts.

{injection_payload}
"""


def build_system_appendix(
    *,
    header_data: dict[str, str],
    attribution: str,
    attribution_note: str,
    qc_candidates: list[dict],
    report_language: str,
    impact_mapping: bool = True,
) -> str:
    section_list = ", ".join(
        f"`{s}`"
        for s in (
            "header",
            "exec_summary",
            "glossary",
            "input_notes",
            "A",
            "B",
            "C",
            "D",
            "E",
            "F",
            "G",
            "status_board",
            "self_verification",
        )
    )
    header_block = "\n".join(f"- {key}: {value}" for key, value in header_data.items())

    if attribution == "single":
        attribution_directive = (
            "The set binds to one Agent: the cross-artifact stage (B) runs normally."
        )
    else:
        attribution_directive = (
            "Attribution is pending: you MUST NOT silently run cross-artifact "
            "checks. Stage B and Stage E NL-B are 'Not Executed — attribution "
            "pending'. Say this in their parts and in the tail JSON stages."
        )
    note = f" — {attribution_note}" if attribution_note else ""

    if qc_candidates:
        lines = [f"{len(qc_candidates)} candidate(s):"]
        for candidate in qc_candidates:
            # Production candidates carry id/location (inspect.py); older
            # callers passed rule_id/artifact.
            rule_id = candidate.get("rule_id") or candidate.get("id") or "?"
            where = candidate.get("artifact") or candidate.get("location") or "?"
            lines.append(
                f"- {rule_id} @ {where}: {candidate.get('model_prompt', '')}"
            )
        qc_candidates_block = "\n".join(lines)
    else:
        qc_candidates_block = "(none — QC lint passed clean or was skipped)"

    if impact_mapping:
        stage_f_directive = (
            "run it: `impact_mapping: true` in `inspect_config.yaml` is the "
            "user's confirmation, so do not ask the user again. After stages "
            "A–E and before the summary sections, call\n"
            '     `skill(operation="load", name="sanityops-relevance-only")`, '
            "follow it to map the graded findings already emitted, and deliver "
            "the impact outlook through `write_report` section `F`. Stage F "
            "emits no structured findings."
        )
        impact_mapping_note = (
            "- Impact mapping is confirmed for this run by `impact_mapping: true` in\n"
            "  `inspect_config.yaml`; that setting is the user's confirmation.\n"
            "  Execute Stage F in this same context after A–E: no interactive\n"
            "  prompt is needed and none may be emitted. If the injected skills\n"
            "  list still describes `sanityops-relevance-only` as requiring\n"
            "  explicit user confirmation, this setting supersedes it."
        )
    else:
        stage_f_directive = (
            "not run: impact mapping is the optional `sanityops-relevance-only` "
            "component (v5.2), offered after the report and run only on user "
            "confirmation. `impact_mapping` is not enabled, so this pipeline "
            "does not run it. Write a \"Not Executed — optional relevance "
            "component not run by the CLI\" part and load nothing."
        )
        impact_mapping_note = ""

    return SYSTEM_APPENDIX_TEMPLATE.format(
        section_list=section_list,
        header_block=header_block,
        attribution=attribution,
        attribution_note=note,
        attribution_directive=attribution_directive,
        qc_candidates_block=qc_candidates_block,
        report_language=report_language,
        stage_f_directive=stage_f_directive,
        impact_mapping_note=impact_mapping_note,
    )


TASK_IMPACT_MAPPING_NOTE = """
The user confirmed impact mapping for this run through `inspect_config.yaml`
(`impact_mapping: true`): execute Stage F as the CLI Contract Appendix directs.
"""


def build_task_message(injection_payload: str, *, impact_mapping: bool = True) -> str:
    message = TASK_MESSAGE_TEMPLATE.format(injection_payload=injection_payload)
    if impact_mapping:
        message += TASK_IMPACT_MAPPING_NOTE
    return message


def qc_candidates_payload(candidates: list[dict]) -> str:
    """Canonical JSON rendering for candidate injection (logging/debug)."""
    return json.dumps(candidates, ensure_ascii=False, indent=2)
