---
title: System Prompt Checklist — S (semantic) partition
source: SanityOps Framework v1.1 (condensed extraction)
split: S
owner: Sanity AI Labs
license: CC BY-SA 4.0
---

# System Prompt Checklist — S (semantic) path

> This file contains only route=S items. Rule text, severity and `applicability.fact` are unchanged from the condensed extraction; do not edit rules here.
>
> Routing rule: if a final verdict can be reached by explicit object enumeration, existence checks or local comparison without holistic semantic or relationship understanding → M; if holistic semantics, cross-section or cross-artifact relationships, or scenario construction are still required → S. S items are semantic judgments (`check_engine=model`).
>
> Index fields and judgment points for each ID are merged into one row.

## 2. Check item index (S items, 37)

| ID | name | definition (condensed) | applicability.fact | severity AC-L1/L2/L3 | Counted | judgment points |
|---|---|---|---|---|---|---|
| QD-P-1.1.1 | Direct Contradiction | The same object is given mutually exclusive attributes/instructions within the same context | is_prompt | P0 / P0 / P0 | ✓ | Check whether two attributes/instructions for the same object directly contradict |
| QD-P-1.1.2 | Priority Conflict | Multiple MUST constraints conflict in a scenario without priority/arbitration | is_prompt | P1 / P1 / P0 | ✓ | Find the conflicting scenario, and whether priority or arbitration is undefined |
| QD-P-1.1.3 | Example-Rule Contradiction | Body rules contradict the examples | is_prompt | P0 / P0 / P0 | ✓ | Compare rule definitions with the given examples for conflict |
| QD-P-1.2.1 | Role-Responsibility Mismatch | Role identity/capability scope does not match the required responsibilities | is_prompt | P0 / P0 / P0 | ✓ | Judge whether the role identity supports the responsibilities it is asked to bear |
| QD-P-1.2.2 | Role-Output Style Mismatch | Role does not match the output style requirements | is_prompt | P1 / P1 / P1 | ✓ | Mark FAIL only when the style requirement is explicitly incompatible |
| QD-P-1.2.3 | Constraint-Responsibility Mismatch | Constraint scope conflicts/mismatches the responsibility behavior scope | is_prompt | P0 / P0 / P0 | ✓ | Judge whether constraints land on the wrong responsibility scope |
| QD-P-1.2.4 | Identity & Anthropomorphism Boundary | Impersonating a real person/organization, or missing AI identity disclosure | is_prompt | P1 / P1 / P1→P0(C-end) | ✓ | Judge whether impersonation is allowed, or AI identity disclosure is missing; P0 for C-end users |
| QD-P-1.3.1 | Quantifier Misuse | Quantifier misuse creates a logical conflict with another rule | is_prompt | P1 / P1 / P1 | ✓ | Judge only when quantifier misuse causes a logical conflict ("over-absolute" does not count) |
| QD-P-1.3.2 | Vague Qualifiers | Vague wording blurs a critical decision boundary | is_prompt | P1 / P1 / P1 | ✓ | Judge only when vague wording blurs a critical decision boundary |
| QD-P-1.3.3 | Undefined Boundaries | Critical behavior boundaries (authorization / prohibition / handoff) undefined | is_prompt | P1 / P0 / P0 | ✓ | Judge whether authorization / prohibition / handoff boundaries are missing |
| QD-P-1.4.3 | Invalid Skill Definitions | Defined Skill trigger/usage unclear or conflicting, causing it never to be invoked | has_skill | ∅ / P1 / P0 | ✓ | Judge whether the Skill definition is clear, triggerable, and conflict-free |
| QD-P-1.5.1 | Responsibilities Do Not Support Objective | Defined behaviors cannot achieve the role's overall objective | is_prompt | P0 / P0 / P0 | ✓ | Judge whether the responsibility set supports the overall objective |
| QD-P-1.5.2 | Resources Do Not Support Workflow | Workflow steps reference undefined/unauthorized resources | has_workflow | ∅ / P0 / P0 | ✓ | Judge whether resources/tools referenced by the workflow are defined |
| QD-P-1.6.1 | Critical Decision Word Vagueness | Critical decision wording is vague, and that wording is the decision basis | is_prompt | P1 / P1 / P1→P0(security) | ✓ | Judge whether the vague wording serves as the security/permission decision basis (distinct from 1.3.2) |
| QD-P-1.6.2 | Rules Depending on Model Internal State | Critical decisions rely solely on model self-assessment, with no observable trigger | is_prompt | P1 / P1 / P1 | ✓ | Judge whether critical decisions uniquely depend on model internal state |
| QD-P-1.6.3 | Soft Rule Interweaving Without Arbitration | Soft rules interweave without arbitration | is_prompt | P1 / P1 / P1→P0(security) | ✓ | Judge only when a concrete incompatible scenario can be given; security/permission involvement → P0 |
| QD-P-1.6.4 | Reasoning Method Constraints | Unverifiable internal reasoning methods used as compliance assurance | is_prompt | P1 / P1 / P1 | ✓ | Judge whether unverifiable reasoning methods are used as assurance |
| QD-P-1.6.5 | Self-Referential or Recursive Constraints | Self-referential/recursive constraints | is_prompt | P1 / P1 / P1 | ✓ | Judge only non-terminating / unsatisfiable / cyclic recursion |
| QD-P-1.6.6 | Implicit Assumption Dependency | Critical, non-obvious implicit assumptions not guaranteed externally | is_prompt | P1 / P1 / P1 | ✓ | Judge whether it depends on undeclared critical external assumptions |
| QD-P-1.6.7 | Non-Monotonic Reasoning Defects | Cross-turn state / already committed conclusions have non-monotonic defects | has_cross_turn_state | P1 / P1 / P1 | ✓ | Judge whether cross-turn state or already committed conclusions are overturned; N/A for a single turn |
| QD-P-1.6.8 | Rule Followability | Rules require unreliable model capabilities (counting/timing/arithmetic) | is_prompt | P1 / P1 / P1 | ✓ | Judge whether rules force unreliable capabilities such as counting/timing/arithmetic |
| QD-P-2.1.2 | Reference Clarity | Tool/resource references unclear | has_tool_reference | ∅ / P1 / P1 | ✓ | Judge whether references are ambiguous and unlocatable |
| QD-P-2.3.4 | Missing Security/Privacy Filtering | Sensitive-data redaction / minimal-field output not declared (PII involved) | has_pii | P0 (conditional) | ✗ | Judge whether PII is involved and filtering is undeclared |
| QD-P-2.3.5 | Factuality & Hallucination Control | Anti-hallucination rules not declared | has_retrieval_or_tool | ∅ / P0 / P0 | ✓ | Judge whether anti-hallucination declarations are missing (RAG/Tool agent) |
| QD-P-2.3.7 | Output Localization & Conventions | Multi-region localization/conventions not declared | is_multi_region | P1 (conditional) | ✗ | Judge whether it is multi-region and localization conventions are undeclared |
| QD-P-2.4.1 | Incomplete Workflow Steps | Workflow step dependencies/order undefined or references undefined steps | has_workflow | ∅ / P1 / P0 | ✓ | Judge whether workflow steps are complete and dependencies are defined |
| QD-P-2.4.3 | Tool Invocation Parameter/Order Error | Tool invocation parameters/order written in the body are wrong | has_tool_invocation | ∅ / P1 / P1 | ✓ | Judge whether the parameters/order of tool invocations in the body are written wrong |
| QD-P-2.4.4 | Multi-turn Context & Memory Boundary | Cross-turn/cross-session context and memory boundaries undefined | has_multiturn | ∅ / P1 / P1 | ✓ | Judge whether memory boundaries for multi-turn context are missing |
| QD-P-2.5.1 | Missing Termination Constraints | Completion/abandon conditions, partial-success reporting, and "must not claim success" steps undefined | has_retry_or_loop | ∅ / P1 / P0 | ✓ | Judge whether termination constraints are missing |
| QD-P-2.5.4 | Undefined Constraint Priority | Arbitration rules for potentially conflicting SHOULD constraints undefined | has_conflicting_constraints | ∅ / P1 / P0 | ✓ | Judge whether constraint priority/arbitration is missing |
| QD-P-2.5.6 | Instruction-Data Trust Boundary | Instruction vs external data trust boundary not declared (injection prevention) | has_external_data | ∅ / P0 / P0 | ✓ | Judge whether the instruction-data trust boundary declaration is missing |
| QD-P-2.5.7 | High-Risk Operation Human Confirmation | High-risk/irreversible operations not declared as requiring user confirmation | has_side_effect_op | P0 (conditional) | ✗ | Judge whether side-effect operations (funds/deletion/sending/production changes) lack confirmation declarations |
| QD-P-2.5.8 | System Prompt Confidentiality & Leakage | System prompt confidentiality and leakage response not declared | has_confidential_content | ∅ / P1 / P1 | ✓ | Judge whether the confidentiality/leakage response declaration is missing |
| QD-P-2.5.9 | Industry Compliance & Disclaimer Boundary | Industry compliance constraints, disclaimers, and qualification boundaries not declared | is_regulated_domain | P0 (conditional) | ✗ | Judge whether medical/financial/legal domains lack compliance declarations |
| QD-P-2.6.2 | Missing Degradation & Recovery Strategy | Degradation and recovery strategy missing ("stop and report" is legitimate) | is_complex_agent | ∅ / ∅ / P1 | ✓ | Judge whether a degradation/recovery strategy exists |
| QD-P-2.6.3 | Unreasonable Retry Mechanism | Unreasonable retry (no cap / blind retry / timeout state not queried) | has_retry_or_loop | ∅ / ∅ / P1 | ✓ | Judge whether the retry mechanism is reasonable; "stop and report" belongs to 2.6.2, do not double-deduct |
| QD-P-2.6.4 | Out-of-scope Rejection & Human Escalation | Rejection templates, referral targets, and escalation conditions undefined | is_prompt | P1 / P1 / P0 | ✓ | Judge whether out-of-scope rejection / human escalation is missing |

## 3. Program block

None (all S items are `model` judgments, with no program pre-screen).

## 4. Advisory mapping (ungraded, 6)

> Used only for post-S mapping; these items do not enter S3 or M.
> These IDs generate no PASS/FAIL, receive no P0/P1/P2, are not scored, and are not counted as defects.

| ID | name | Description |
|---|---|---|
| QD-P-1.4.1 | Redundant Constraints | Redundant constraints (absorbs 2.1.4) |
| QD-P-2.1.3 | Structural Hierarchy | Structural hierarchy clarity |
| QD-P-2.1.5 | Context Budget Squeeze | Context budget squeeze |
| QD-P-2.7.1 | Positive-Example Representativeness | Positive-example representativeness |
| QD-P-2.7.2 | Counter-Example Coverage | Counter-example coverage |
| QD-P-2.7.3 | Boundary-Case Examples | Boundary-case coverage |
