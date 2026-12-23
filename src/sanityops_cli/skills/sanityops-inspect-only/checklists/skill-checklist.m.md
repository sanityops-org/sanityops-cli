---
title: Skill Inspection Checklist — M (mechanical) partition
source: SanityOps Framework v1.1 (condensed extraction)
split: M
owner: Sanity AI Labs
license: CC BY-SA 4.0
---

# Skill Inspection Checklist — M (mechanical) path

> This file contains only route=M items. Rule text, severity and `applicability.fact` are unchanged from the condensed extraction; do not edit rules here. In this Pure-Markdown implementation, `program` and `hybrid` describe the source rule's method class, not an operation that is executed. Any parenthesized keyword/similarity pre-screen is a design cue only; it is not performed. Judge directly visible text where the relevant fact is clear, and record parser, decoder, normalizer, OCR, external-database or other mechanical work as `X` / not executed.
>
> Routing rule: if a final verdict can be reached by explicit object enumeration, existence checks or local comparison without holistic semantic or relationship understanding → M. M items = QD-S-0 structural gate (`program`, deterministic) + count/boundary/unbounded-wording scans (`hybrid`; the model only confirms the local judgment "is it really missing / really unbounded").
>
> Discovery/assessment overlap note: the "missing declaration / existence" items (1.5 / 3.2 / 3.3 / 3.5 / 3.7 / 5.3) are listed in both S and M so semantic discovery can surface evidence while M supplies the deterministic-style assessment path. In this Pure-Markdown implementation, S is discovery-only for these shared IDs; M owns the single final verdict. Do not run two independent judgments or rely on deduplication to hide repeated work. The parenthesized pre-screen terms remain cues only; no mechanical keyword scan is executed. Other existence/semantic items (e.g., 1.4 read/write/delete classification, 4.x failure/security contracts) remain S-only.
>
> Index fields, judgment points and program pre-screen signals for each ID are merged into one row; for `program` items the judgment-points column is the former Program block's mechanical signal, and for `hybrid` items it is the model confirmation point (pre-screen keywords in parentheses).

## 2. Check item index (M items, 21)

| ID | name | applicability.fact | severity OR-L1/L2/L3 | Counted | judgment points |
|---|---|---|---|---|---|
| QD-S-0.1 | Required Field Presence | is_skill | gate | ✗ (baseline) | Required fields (name/description etc.) missing |
| QD-S-0.2 | Field Content Non-Empty | is_skill | gate | ✗ (baseline) | Required field empty or pure whitespace |
| QD-S-0.3 | Syntax Parsability | is_skill | gate | ✗ (baseline) | YAML frontmatter / Markdown structure unparseable |
| QD-S-0.4 | Field Type Validity | is_skill | gate | ✗ (baseline) | Field value type mismatch (enum/boolean/number/list) |
| QD-S-0.6 | Minimum Structural Completeness | is_skill | gate | ✗ (baseline) | No locatable minimal structure (referenceable location / checkable unit) |
| QD-S-0.7 | Dependency & Resource Existence | is_skill | gate | ✗ (baseline) | Referenced script/template/downstream Skill does not exist or does not parse (credentials/abnormal URL/PII → EX cross-reference) |
| QD-S-0.8 | Metadata Completeness | is_skill | gate | ✗ (baseline) | version/owner/changelog missing or untraceable |
| QD-S-0.9 | description Length Budget | is_skill | gate (SHOULD) | ✗ (baseline) | description exceeds the token budget (SHOULD) |
| QD-S-1.1 | Input Boundary Missing | is_skill | P1 / P0 / P0 | ✓ | Confirm whether input quantity/size upper bounds are truly missing (program only checks input limit keywords like max_items/max_chars/limit; a keyword hit ≠ declared, semantic verification required) |
| QD-S-1.2 | Output Size Missing | is_skill | P1 / P1 / P1 | ✓ | Confirm whether the output size upper bound is truly missing (program only checks output limit keywords like max_total_chars) |
| QD-S-1.3 | Execution Resource Boundary Missing | has_tool_invocation | ∅ / P0 / P0 | ✓ | Confirm whether retry/invocation-count/timeout boundaries are truly missing (program only checks execution boundary keywords like max_tool_calls/max_retries/timeout_seconds) |
| QD-S-1.5 | Data Source Boundary Missing | has_data_access | ∅ / P1 / P0 | ✓ | Confirm whether data-source access exists and allowed/prohibited source declarations are truly missing (program only checks for access keywords like database/file/API/read/external/history without source-boundary keywords like source/allowed/forbidden/forbidden_sources) |
| QD-S-2.1 | Unbounded Quantity Declaration | is_skill | P1 / P0 / P0 | ✓ | Confirm whether unbounded quantifiers (all/every/entire/complete) truly have no quantity cap |
| QD-S-2.2 | Unterminated Execution Declaration | has_tool_invocation | ∅ / P0 / P0 | ✓ | Confirm whether wording such as keep trying/until success/ensure complete/persist until truly has no termination condition |
| QD-S-2.3 | Open-Ended Enumeration in Structure | is_skill | ∅ / P1 / P1 | ✓ | Confirm whether etc./and others/such as truly leave the model free to add entries itself |
| QD-S-2.4 | Broad Capability Verbs | is_skill | ∅ / P1 / P0 | ✓ | Confirm whether broad verbs such as manage/handle/coordinate/automate/process/address truly have no non_goals constraint |
| QD-S-3.2 | Missing Deactivation Conditions | is_skill | ∅ / P1 / P0 | ✓ | Confirm whether forbidden_when / deactivation conditions are truly missing (program only checks keywords like forbidden_when/deactivate/disable/not applicable) |
| QD-S-3.3 | Missing Ambiguous Input Handling | is_skill | P1 / P1 / P0 | ✓ | Confirm whether on_empty_input / on_insufficient_input are truly missing and whether it defaults to auto-completion (program only checks keywords like on_empty_input/empty input/missing input/insufficient info) |
| QD-S-3.5 | Undeclared Default Behavior | is_skill | ∅ / P1 / P0 | ✓ | Confirm whether key branches truly lack default/fallback behavior definitions (pre-screen keywords: default/fallback; otherwise not a pre-screen keyword) |
| QD-S-3.7 | Output Structure Contract Missing | is_skill | ∅ / P1 / P1 | ✓ | Confirm whether the output structure contract is truly missing (program only checks output-structure keywords like output_format/output format/return fields/empty_result); distinct from QD-S-1.2 (size) and QD-S-2.3 (open enumeration) |
| QD-S-5.3 | Undeclared Environment Boundaries | has_environment_access | ∅ / P1 / P0 | ✓ | Confirm whether environment boundary declarations are truly missing (program only checks environment access keywords like environment/production/deploy/live without boundary keywords like forbid production/allowed environment) |

