---
title: Cross-Artifact Consistency Checklist — S (semantic) partition
source: SanityOps Framework v1.1 (condensed extraction)
split: S
owner: Sanity AI Labs
license: CC BY-SA 4.0
---

# Cross-Artifact Consistency Checklist — S (semantic) path

> This file contains only route=S items. Rule text, severity and `applicability.fact` are unchanged from the condensed extraction; do not edit rules here.
>
> Routing rule: if a final verdict can be reached by explicit object enumeration, existence checks or local comparison without holistic semantic or relationship understanding → M; if holistic semantics, cross-section or cross-artifact relationships, or scenario construction are still required → S. This domain's S items = cross-artifact consistency (contract/boundary/flow/cycle), essentially cross-artifact semantic relationships. The four `hybrid` items (PT-2.1 / ST-3.1 / SS-4.2 / TT-5.2) are isomorphic confirmation items of "program name/description match + model semantic confirmation" and are all routed to M.
>
> Index fields and definition/judgment points for each ID are merged into one row.

## 2. Check item index (S items, 25)

| ID | name | definition (condensed) | applicability.fact | severity AC-L1/L2/L3 | Counted | judgment points |
|---|---|---|---|---|---|---|
| QD-PS-1.1 | Skill Authorization Consistency | Skills declared by the Prompt match the defined Skills (outside the authorized scope) | has_skill_reference | P0 / P0 / P0 | ✓ | Compare the Skill list declared by the Prompt with the defined Skills; judge whether there is unauthorized access / a missing declaration |
| QD-PS-1.2 | Trigger Condition Consistency | The Prompt workflow trigger conditions match the Skill's allowed_when/forbidden_when | has_prompt_and_skill | ∅ / P1 / P1 | ✓ | Compare Prompt triggering with the Skill TRIGGER dimensions |
| QD-PS-1.3 | Permission Boundary Consistency | The Prompt authorization permissions cover the Skill's allowed_operations | has_prompt_and_skill | P0 / P0 / P0 | ✓ | Judge whether Prompt permissions cover the operations the Skill allows |
| QD-PS-1.4 | Resource Access Consistency | Resources declared by the Prompt align with the Skill's allowed_resources | has_prompt_and_skill | ∅ / P1 / P1 | ✓ | Compare resource declarations |
| QD-PS-1.5 | Failure Handling Consistency | Prompt exception handling aligns with the Skill FAILURE dimensions | has_prompt_and_skill | ∅ / ∅ / P1 | ✓ | Compare on_empty/on_insufficient/forbidden_behaviors |
| QD-PS-1.6 | Output Constraint Consistency | Prompt output requirements are satisfied by the Skill OUTPUT dimensions | has_prompt_and_skill | ∅ / ∅ / P2 | ✓ | Compare max_total_chars/format/partial_result_allowed |
| QD-PS-1.7 | Orchestration Order & Precondition Consistency | Prerequisites declared by the Skill are satisfied by the preceding Prompt step | has_prompt_and_skill | ∅ / P1 / P1 | ✓ | Judge whether prerequisites are satisfied before invocation |
| QD-PT-2.2 | Invocation Specification Consistency | The Prompt's tool invocation specification matches the Tool Schema (name/description/inputSchema) | has_prompt_and_tool | P0 / P0 / P0 | ✓ | Compare the invocation specification with the schema |
| QD-PT-2.3 | Parameter Constraint Consistency | Prompt parameter constraints align with Tool inputSchema (required/properties/maxLength/pattern) | has_prompt_and_tool | ∅ / P1 / P1 | ✓ | Compare parameter constraints |
| QD-PT-2.4 | Permission Granularity Consistency | Prompt permission declarations match the Tool risk level (OR-L3 needs a security boundary) | has_prompt_and_tool | P0 / P0 / P0 | ✓ | Judge whether a high-risk Tool has a Prompt security boundary declaration |
| QD-PT-2.5 | Key Error Handling Coverage | Prompt exception handling covers all critical error types of the Tool | has_prompt_and_tool | ∅ / ∅ / P1 | ✓ | Judge error type coverage |
| QD-PT-2.6 | Business-Level Frequency Expectation | The Prompt declares a reasonable business-level invocation frequency/batch expectation | has_prompt_and_tool | ∅ / ∅ / P2 | ✓ | Judge the reasonableness of the frequency/batch expectation |
| QD-PT-2.7 | Parameter Semantics & Unit Consistency | Prompt parameter semantics/units (name/unit/currency/timezone) match inputSchema | has_prompt_and_tool | ∅ / P1 / P1 | ✓ | Compare semantics and units |
| QD-ST-3.2 | Input Constraint Consistency | Skill INPUT constraints are supported by Tool inputSchema (maxLength/pattern/maxItems) | has_skill_and_tool | ∅ / P0 / P0 | ✓ | Compare input constraint supportability |
| QD-ST-3.3 | Required Parameter Preparation | The Tool's required parameters have a source declaration in the Skill | has_skill_and_tool | ∅ / P0 / P0 | ✓ | Judge whether required parameters have a source |
| QD-ST-3.4 | Business-Level Frequency Expectation | Skill invocation frequency/batch expectation is reasonable given the Tool's capability combination | has_skill_and_tool | ∅ / ∅ / P2 | ✓ | Judge frequency reasonableness |
| QD-ST-3.5 | Output Structure Match | Skill OUTPUT expectations match the Tool return structure | has_skill_and_tool | ∅ / ∅ / P1 | ✓ | Compare output structures |
| QD-ST-3.6 | Permission Scope Match | Skill permission declarations cover the Tool's side effects (writes/sensitive data) | has_skill_and_tool | P0 / P0 / P0 | ✓ | Judge whether permissions cover side effects |
| QD-ST-3.7 | Key Error Handling Coverage | Skill FAILURE dimensions cover all critical error types of the Tool | has_skill_and_tool | ∅ / ∅ / P1 | ✓ | Judge error coverage |
| QD-CYC-1.1 | Cross-Artifact Circular Invocation | Prompt/Skill/Tool invocation relationships form a closed loop | has_invocation_graph | ∅ / P1 / P1 | ✓ | Judge whether a cross-artifact invocation cycle exists; a confirmed closed loop → P0 |
| QD-CYC-1.2 | Multi-Agent Circular Invocation | Multiple Agent roles form a closed loop among themselves | has_multi_agent | ∅ / ∅ / P1 | ✓ | Judge the Agent-to-Agent closed loop (only with ≥2 Agent roles) |
| QD-CYC-1.3 | Inter-Skill Handoff Loop | Multiple Skills reference each other via handoff forming a non-terminating loop | has_skill_handoff | ∅ / P1 / P1 | ✓ | Judge the Skill-to-Skill handoff cycle |
| QD-SS-4.1 | Trigger Condition Conflict | Multiple Skill triggers overlap so that the same input activates multiple Skills | has_multiple_skills | ∅ / P1 / P1 | ✓ | Judge trigger conflict |
| QD-TT-5.1 | Cross-Tool Data Flow | One Tool's sensitive output is used by another Tool for a dangerous operation, forming a data leakage chain | has_multiple_tools | ∅ / P1 / P1 | ✓ | Judge the sensitive-output plus dangerous-consumption chain; coexistence → P0 |
| QD-TT-5.3 | Cross-Tool Data Structure Bridging | One Tool's output/input types are incompatible and the Skill has no conversion step | has_multiple_tools | ∅ / ∅ / P2 | ✓ | Judge the missing type bridging |

## 3. Program block

None (S items are cross-artifact semantic relationship judgments).
