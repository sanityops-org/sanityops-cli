---
title: SanityOps Inspect Only — Ledger Gate (explicit edges + two-layer guard + minimal ledger)
source: SanityOps Framework v1.1 (execution vehicle; adds no new rule semantics)
owner: Sanity AI Labs
license: CC BY-SA 4.0
---

# Ledger Gate

> Companion to `sanityops-inspect-only/COMPONENT.md` §2. The host model loads it once in the same context and reuses it: when Phase S registers invocation edges, and when cross-artifact reconciliation runs. It defines no rules and changes no rule semantics, severity, or report contract. It is a pure-Markdown instruction set — no scripts, no sub-agents, no intermediate candidate files.

This gate lowers cross-artifact variance by replacing free-form discovery of invocation edges with explicit registration, then reconciling only the entries that pass a two-layer guard. It is not a full per-rule confirmation ledger.

## 1. Explicit invocation edges (mechanism A)

For each object, positively extract every reference edge its own `#### Full verbatim body` declares, whether or not the referenced object exists. Do not reuse the extract layer's reference table — that table records only unresolved references and omits already-resolved invocation edges.

Edge record:

```text
source       // object_ref: type + name, e.g. "skill:berth_scheduling"
target       // referenced name, e.g. "query_vessel_plan"
relationship // tool call | skill dep | handoff | delegation | agent role
state        // declared
evidence     // shortest verbatim text supporting the edge
loc          // section/heading where it appears
```

Edge registration replaces free-form discovery of **invocation edges only**. It does not replace relationship discovery that still needs whole-text semantics: trigger conflicts, cross-tool data flow, name/description competition, and the like.

### Tool-reference rule (decide by declared semantics, not by heading)

Classify by declared semantics, not by the heading (`Available Operations` / `Query Tools` / `Command Tools`):

- A name that defines an internal operation only, matches no Tool object, and is not invoked as an external tool → **internal operation, not a tool reference**.
- A name in a structured tool list, an explicit tool reference, or invoked as an external tool → **tool reference**; the `Call <tool>` verb is not required.
- Similarity between an internal operation name and a tool name (e.g. `analyze_consumption` vs `energy_analyze_consumption`) alone creates no edge; create the edge only when the name is actually referenced as an invoked tool.

Rules gated on `has_skill_and_tool` (e.g. QD-ST-3.2/3.3) take applicability from the checklist's own `applicability.fact`; never collapse them to group N/A just because no tool-call edge was found.

## 2. Two-layer guard (mechanism B)

### First layer — structural guard (load control only)

Decide only whether to load the group and set up the check scope. **Never** pre-judge a whole group as N/A or skip it here. Final N/A comes only from the second layer's `applicability.fact`. For existence rules, the missing target is itself the defect to report — a missing target object is never a skip condition.

| Group | Load condition (load control only) |
|---|---|
| QD-PS-* | at least one Prompt or Skill object exists, or an explicit Prompt→Skill reference is declared (including a declared reference whose target is missing) |
| QD-PT-* | a Prompt object exists or a Prompt→Tool reference is declared (including a declared reference whose target is missing) |
| QD-ST-* | a Skill object exists or a Skill→Tool reference is declared (including a declared reference whose target is missing) |
| QD-SS-* | ≥2 Skill objects or an explicit cross-Skill trigger / handoff relation |
| QD-TT-* | ≥2 Tool objects or an explicit cross-Tool data-flow / semantic-competition relation |
| QD-CYC-* | ≥2 distinct objects can form an invocation edge, or an explicit edge connects distinct objects |
| Permission 4.x | a delegation edge or responsibility baseline exists |
| NL-B 6~10 | multiple objects + reference edge |

### Second layer — per-item guard

After loading, obey each item's own `applicability.fact` from the checklist. Do not substitute the first-layer table, and do not let the first-layer table override the checklist.

### Applicability fact resolution

Resolve these facts from the already-loaded IR inventory and Phase S edge registry. Reuse those facts; do not add a read, scan, inspection pass, script, or model call.

| `applicability.fact` | True exactly when | It does **not** require / imply |
|---|---|---|
| `has_prompt_and_skill` | The same in-scope agent/system inventory contains ≥1 Prompt and ≥1 Skill. | An explicit Prompt→Skill invocation edge. |
| `has_prompt_and_tool` | The same in-scope agent/system inventory contains ≥1 Prompt and ≥1 Tool. | An explicit Prompt→Tool invocation edge. |
| `has_skill_and_tool` | The same in-scope agent/system inventory contains ≥1 Skill and ≥1 Tool. | An explicit Skill→Tool invocation edge. |
| `has_multiple_skills` | The same in-scope inventory contains ≥2 distinct Skill objects. | A declared Skill→Skill handoff. |
| `has_multiple_tools` | The same in-scope inventory contains ≥2 distinct Tool objects. | A declared Tool→Tool data-flow edge. |
| `has_skill_reference` | The relevant Prompt's full visible body explicitly names at least one Skill reference/target. | That the named Skill exists; a missing target still satisfies the fact. |
| `has_tool_reference` | The relevant source body explicitly names at least one Tool reference/target (Prompt for QD-PT-2.1; Skill for QD-ST-3.1), including a structured tool list or external-tool invocation. | That the named Tool exists; a missing target still satisfies the fact. |
| `has_invocation_graph` | The registered invocation-edge set contains at least one explicit edge between distinct in-scope objects. | That a cycle exists; cycle absence after checking the graph is PASS. |
| `has_multi_agent` | The same in-scope system contains ≥2 distinct Agent roles. | Merely having multiple files, Skills, or Tools. |
| `has_skill_handoff` | The registered edge set contains at least one explicit Skill→Skill handoff. | Merely having multiple Skills or shared domain vocabulary. |

The first five facts are **structural inventory facts**, not invocation-edge tests. When one is true, assess the rule's relevant object pair(s) even if no explicit invocation edge was registered. Only rules whose own fact is an explicit reference/graph/handoff fact require that edge or reference. Collection mode must never combine unrelated artifacts to make one of these facts true.

A true applicability fact opens the check; it does not assert a defect. A false fact excludes only the affected rule instance, not every rule in the group. Never replace a true pair-level fact with a group-wide N/A because no invocation edge or defect candidate was found.

### Item-level N/A rule

Record `N/A` only when either (a) the item's own `applicability.fact` is false for that instance, or (b) the authoritative checklist/stability rule documents a rule-specific comparison precondition and that precondition is absent. Add a one-sentence `basis` naming the exact false fact or missing rule-specific precondition.

Do not use N/A to mean "no mismatch/defect/overlap/flow was found." If the fact is true and the complete applicable comparison finds no defect, record `PASS`. If the applicable evidence is ambiguous, record `UNCERTAIN`; if a required mechanical capability or evidence source is unavailable, record `X` / not executed.

For existence rules, a missing target means `has_tool_reference` is satisfied and the verdict is FAIL, not N/A. Absence of a declared edge is not a reason for N/A under `has_prompt_and_skill`, `has_prompt_and_tool`, or `has_skill_and_tool`.

## 3. Minimal ledger (mechanism C)

The ledger is not a full per-item confirmation. It covers only:

1. cross items whose relationship group is activated by §2 and whose item-level applicability is satisfied;
2. the 7 single-object high-drift items only when their owning domain is active: QD-P-1.2.4, QD-P-2.2.4, QD-P-2.5.2, QD-P-2.6.2, QD-P-2.3.6, QD-S-2.1, QD-S-3.4.

The 29 Cross IDs are divided into the 4 M items (QD-PT-2.1, QD-ST-3.1, QD-SS-4.2, QD-TT-5.2) and the 25 S items (QD-PS-1.1–1.7, QD-PT-2.2–2.7, QD-ST-3.2–3.7, QD-CYC-1.1–1.3, QD-SS-4.1, QD-TT-5.1, QD-TT-5.3). Load and judge only IDs belonging to activated groups. If one Cross group is inactive, none of its IDs enters this ledger or Coverage; do not fill inactive-group rows with N/A simply because another group is active.

Ledger record:

```text
rule_id      // e.g. "QD-ST-3.1"
object_ref   // source object for single-object / existence items
relation_id  // "source→target" for cross relationship items
fact_key     // distinguishes distinct facts under the same object+rule; leave empty for single-fact items
verdict      // FAIL | PASS | N/A | UNCERTAIN
evidence_loc // section/heading
```

No verbatim text in the ledger; only FAIL carries original text + location into the final report.

### Instance unit & counting (fixes the 1↔23 conflict)

- Existence/reference items (QD-PT-2.1, QD-ST-3.1): count per **source object** — one prompt/skill is one instance; its multiple missing tool names go into that instance's `fact_key` list and do not open extra instances. When `relation_id` is empty, deduplicate on `object_ref`.
- Parameter/field comparison items (QD-PT-2.2/2.3, QD-ST-3.2/3.3, …): count per **compared object** — each tool declared by each prompt/skill is one instance; do not add instances per mismatching parameter. Parameter mismatches go into that instance's issues only.
- Other cross relationship items: count per **one relationship**, deduplicate on `relation_id = source→target`, aligned with the merge's cross rule.
- Single-object items: deduplicate on `rule_id + object_ref + fact_key`, aligned with the merge's "same object, same rule, different fact = different defect".

`N/A` always carries a one-sentence `basis`; `PASS` means "applicable and no defect", never "not applicable".

## 4. Three-state gate for absence

| state | meaning | what cross may do |
|---|---|---|
| `declared` | found in full text, with evidence | compare directly |
| `absent_after_full_object_read` | confirmed absent after reading the whole object | the only state allowed to support a "missing/undeclared" conclusion |
| `unknown` | cannot confirm (truncated / unread / unclear boundary) | re-read the source; if still unresolved → Pending, never judge "undeclared" |

A "missing/undeclared" FAIL for cross items may cite only `absent_after_full_object_read`.
