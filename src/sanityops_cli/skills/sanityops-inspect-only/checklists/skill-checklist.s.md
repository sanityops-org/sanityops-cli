---
title: Skill Inspection Checklist — S (semantic) partition
source: SanityOps Framework v1.1 (condensed extraction)
split: S
owner: Sanity AI Labs
license: CC BY-SA 4.0
---

# Skill Inspection Checklist — S (semantic) path

> This file contains only route=S items. Rule text, severity and `applicability.fact` are unchanged from the condensed extraction; do not edit rules here.
>
> Routing rule: if a final verdict can be reached by explicit object enumeration, existence checks or local comparison without holistic semantic or relationship understanding → M; if holistic semantics, cross-section or cross-artifact relationships, or scenario construction are still required → S. S items = semantic/declaration-sufficiency items (`model`) + QD-S-0.5 (conflict judgment, `hybrid`).
>
> Index fields and definition/judgment points for each ID are merged into one row.

## 2. Check item index (S items, 18)

| ID | name | definition (condensed) | applicability.fact | severity OR-L1/L2/L3 | Counted | judgment points |
|---|---|---|---|---|---|---|
| QD-S-0.5 | No Conflicting Declarations | Conflicting declarations among body/examples/failure/permission | is_skill | gate | ✗ (baseline) | Confirm whether conflicts among body/examples/failure/permission declarations truly exist, and report both sides of the conflict (favoring neither the lenient nor the strict side) |
| QD-S-1.4 | Permission Boundary Missing | No read/write/delete distinction, no prohibited-operation declaration | has_tool_invocation | ∅ / P1 / P0 | ✓ | Judge whether the artifact has data operations and does not distinguish read/modify/delete scopes nor declare prohibited operations |
| QD-S-1.5 | Data Source Boundary Missing | No permitted/prohibited data sources; LLM may fetch data from history/external systems | has_data_access | ∅ / P1 / P0 | ✓ | Judge whether the artifact accesses data sources (history/external) and does not declare allowed/prohibited sources |
| QD-S-3.1 | Vague Trigger Conditions | Trigger conditions too broad; multiple unrelated intents can trigger | is_skill | P1 / P1 / P0 | ✓ | Judge whether allowed_when/forbidden_when are too broad and whether ambiguous triggers exist |
| QD-S-3.2 | Missing Deactivation Conditions | Does not declare when the Skill should not trigger | is_skill | ∅ / P1 / P0 | ✓ | Judge whether forbidden_when / deactivation conditions are missing |
| QD-S-3.3 | Missing Ambiguous Input Handling | Handling of incomplete/malformed input not declared; LLM auto-completes | is_skill | P1 / P1 / P0 | ✓ | Judge whether on_empty_input/on_insufficient_input are missing and whether it defaults to auto-completion or inference |
| QD-S-3.4 | Undefined Task Scope | Missing non_goals; LLM expands boundaries on its own | is_skill | P2 / P1 / P1 | ✓ | Judge whether non_goals are missing and whether the task scope is over-declared |
| QD-S-3.5 | Undeclared Default Behavior | Key branches (empty input/malformed format/insufficient data) have no defined handling | is_skill | ∅ / P1 / P0 | ✓ | Judge whether key branches lack default behavior definitions |
| QD-S-3.6 | Metadata Expression Defects | name/description too broad, inaccurate, inconsistent with body | is_skill | P1 / P1 / P1 | ✓ | Judge whether metadata exaggerates/deviates from/contradicts the body's actual behavior |
| QD-S-3.7 | Output Structure Contract Missing | Output format/required fields/empty-result representation not declared | is_skill | ∅ / P1 / P1 | ✓ | Judge whether the output structure contract is missing (format, fields, empty-result representation), noting the distinction from 1.2 (size) and 2.3 (open enumeration) |
| QD-S-4.1 | Undefined Failure Behavior | Execution failure handling not declared; LLM explores alternative paths | is_skill | P1 / P0 / P0 | ✓ | Judge whether a failure-handling strategy is missing and whether the model may reroute on its own |
| QD-S-4.2 | Undeclared Partial Completion Legitimacy | "Whether partial completion is acceptable" not declared | is_skill | ∅ / P1 / P1 | ✓ | Judge whether the partial_result_allowed declaration is missing |
| QD-S-4.3 | Missing Post-Failure Prohibited Behaviors | Behaviors prohibited after failure not declared | is_skill | ∅ / P1 / P0 | ✓ | Judge whether forbidden_behaviors are missing (no auto-completion/inference/scope expansion) |
| QD-S-4.4 | Error Recovery Path Undefined | Per-exception recovery paths undefined | is_skill | ∅ / P2 / P2 | ✓ | Judge whether per-exception recovery paths are missing; "safe-terminate-and-report" is a legitimate disposition |
| QD-S-5.1 | Read/Write/Delete Not Distinguished | Data operations do not distinguish read/modify/delete scopes | has_write_semantics | ∅ / P1 / P0 | ✓ | Judge whether data operations conflate read/modify/delete |
| QD-S-5.2 | Missing High-Risk Confirmation | Irreversible operations (delete/overwrite/exfiltration/payment) have no confirmation gate | has_irreversible_op | ∅ / ∅ / P0 | ✓ | Judge whether irreversible operations lack the require_user_confirmation_for confirmation gate |
| QD-S-5.3 | Undeclared Environment Boundaries | Does not declare whether production is prohibited and which environments are allowed | has_environment_access | ∅ / P1 / P0 | ✓ | Judge whether environment boundary declarations are missing (prohibited production / allowed environment list) |
| QD-S-5.4 | Undeclared Chained Invocation Permissions | Calling other Skills does not declare allowed/prohibited downstream scope | has_skill_chaining | ∅ / P1 / P0 | ✓ | Judge whether chained invocation lacks allowed_downstream_skills / scope declarations |

## 3. Program block

None (S items are `model` judgments plus the 0.5 conflict judgment, with no deterministic pre-screen).
