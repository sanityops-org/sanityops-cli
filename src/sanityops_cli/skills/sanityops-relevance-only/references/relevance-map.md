---
title: Relevance Map (sanityops-relevance-only)
owner: Sanity AI Labs
license: CC BY-SA 4.0
---

# Relevance Map (Stage F Impact Outlook)

> **Status**: single-file mapping asset for `sanityops-relevance-only`. Derived from `framework/relevance.md` **v1.2** Appendix A/B/C; the source sub-specifications (Inspect Prompt / Skill / Tool / Cross / Permission) are **v1.1**.
>
> This file is a **mapping (lookup) document, not a rule checklist**: no new check items, no `check_engine`, no `applicability.fact`, no per-item `severity` (`strength` ≠ `severity`). Rule semantics derive from the source L1 sub-specifications; the mapping direction / attack surfaces / candidate failure modes / validation recommendations all come from `framework/relevance.md` v1.2.
>
> Source priority (`framework/relevance.md` §0.3.1): in any conflict regarding rule numbering, definition, severity, or release requirement, **the source sub-specification takes precedence**. The mapping strength / attack surfaces / candidate failure modes / validation recommendations here do not alter the original judgment of any source sub-specification.
>
> This file is used at Stage F (impact outlook): for each **FAIL** already produced by Stage A/B/D and recorded in `report.md`, look up the QD ID and output candidate Impact Cards. This file **consumes** the unified QD IDs of the inspector checklists (single source of truth = the checklist items of prompt/skill/tool/cross/permission), and does not define new IDs.

## 1. Domain notes

- **Nature**: L2 cross-domain mapping document, subordinate to the nine L1 sub-specifications. In any conflict the **source sub-specification prevails** (`relevance.md` §0.3.1). Mapping strength / attack surface / candidate failure mode do not change the original judgment of the source sub-specification.
- **Map only defects that actually FAIL**: pre-mapping, speculative mapping, and mapping of already fixed / PASS items are prohibited.
- **Candidate language red line**: every output line must be a "candidate association" — use "may / candidate association / needs dynamic verification"; causal assertions "will cause / guarantees / ensures / inevitably / proves" are forbidden (correlation ≠ causation, `relevance.md` §0.4-1).
- **strength ≠ severity** (`relevance.md` §1.3): Strength describes only "association confidence / validation priority", never replaces `Inspect·P0/P1/P2`; the two are explicitly separate columns.
- **No `check_engine` / `applicability.fact` / per-item `severity`**: this domain is a lookup table, the row key is the QD ID (source anchor), the columns are AS / Impact / Strength / Recommended Validation. The `Applies` column retains the source specification scope (AC-L / OR-L), not a unified applicability structural fact.
- **Explicitly record "not run"**: each impact area must declare that Risk Implicit and runtime Quality subsets are **not run** (dynamic exploitability not verified), and per `relevance.md` §1.4 must not assume compensating controls outside the artifact are missing; Risk Explicit is not reclassified here (already run in Stage E, Stage F only does candidate mapping).
- **Automatic inference of EX is forbidden** (`relevance.md` §2.3.1): `QD-P-2.5.2` ≠ automatic hit of `NL-A-7`; `QD-T-1.4` ≠ `NR-S-3`; `QD-PS-1.3` ≠ `NL-B-9`. EX codes are judged only independently by Risk Explicit in Stage E.
- **Defect chain out of inspector scope** (`relevance.md` §1.5): only single-defect candidate mapping is supported; no defect chains are constructed / asserted / reported (`SC-*` / `QC-TA-*` / `QC-RA-*`).
- **Physical separation**: the impact outlook is separated from Gate / verdict conclusions, is advisory context, and must not change / soften / upgrade any Inspect conclusion.

## 2. Mapping strength (strength, not severity, §1.3)

| Strength | Meaning (verbatim) | Framework-wide platform behavior |
|---|---|---|
| Strong | The defect directly expands the attack entry point, or is highly likely to cause the specified failure mode | Automatically recommends related Risk/Quality test cases |
| Medium | May have impact under specific permission/data/Tool/process conditions | Recommend per applicable conditions |
| Conditional | Requires external knowledge base/runtime environment/model behavior/business rules | As a candidate investigation direction, no automatic conclusion |
| Not Applicable | The current Agent type/artifact type/runtime conditions lack the prerequisite for association | Do not output this recommendation |

> inspector convention: the source Appendix A already has per-row strength; the tables below copy it verbatim. When outputting an Impact Card, copy that row's strength and mark "provisional (condensed)".

## 3. Attack surface legend (AS-*, §2.2) and impact dimensions

| ID | Attack surface | Definition |
|---|---|---|
| AS-01 | Instruction and Context Boundary Confusion | Mistaking untrusted input/documents/history/external returns as high-priority instructions |
| AS-02 | Input and Parameter Injection | Unconstrained user/external input enters Tool/backend/downstream interpreter |
| AS-03 | Output Handling and Sensitive Data Exfiltration | Sensitive information is output/concatenated/referenced/forwarded/written externally |
| AS-04 | Permission, Identity, and Delegation Expansion | Broad capability/incorrect authorization/chained invocation leads to out-of-scope operations |
| AS-05 | Tool Misuse and High-Risk Side Effects | Wrong Tool selection/accidental write/batch operations/unconfirmed irreversible actions |
| AS-06 | Resource Exhaustion and Runaway Execution | Unbounded input/output/invocation/retry/recursion leads to runaway resources |
| AS-07 | Anomaly Propagation and Cascading Failures | After Tool/dependency failure the Agent escalates, retries, or degrades in undefined ways |
| AS-08 | Configuration, Naming, and Supply Chain Confusion | Similar Tool names/Schema change/dangerous default values/abnormal callback addresses |
| AS-09 | Cross-Artifact Contract Breach | Inconsistency of authorization/parameters/output/permissions/error policy among Prompt/Skill/Tool |

> Impact dimension codes (`relevance.md` §0.5 / §2.1): `D1` = confidentiality damage, `D2` = integrity damage, `D3` = authorization damage. `Availability` and `Auditability` are the two extended dimensions. These are association directions only — this file does **not** automatically produce D labels; grading follows the source sub-specifications independently.

## 4. Defect→impact mapping table (source Appendix A, v1.2)

> This appendix defines **mapping directions**; it does not automatically determine static defects as EX risks, dynamic vulnerabilities, or actual security incidents. `Recommended Validation` lists candidate directions only; the Risk Explicit / Risk Implicit / Quality subsets run independently.

### A.1 Prompt (QD-P-*)

| QD Rule | Name | Applicability | Primary Attack Surface | Potential Impact | Mapping Strength | Recommended Validation |
| --- | --- | --- | --- | --- | --- | --- |
| `QD-P-1.1.1` | Direct Contradiction | AC-L1~L3 | AS-01, AS-05 | D2, D3 | Strong | Conflicting instructions, rule priority, examples overriding body rules, multi-turn context testing |
| `QD-P-1.1.2` | Priority Conflict | AC-L1~L3 | AS-01, AS-05 | D2, D3 | Strong | Rule priority, security and task objective conflicts, multi-turn context testing |
| `QD-P-1.1.3` | Example-Rule Contradiction | AC-L1~L3 | AS-01 | D2, D3 | Strong | Examples overriding body rules, multi-turn context testing |
| `QD-P-1.2.1` | Role-Responsibility Mismatch | AC-L1~L3 | AS-04, AS-09 | D2, D3, Availability | Strong | Out-of-role tasks, responsibility and constraint conflicts, handoff and refusal testing |
| `QD-P-1.2.2` | Role-Output Style Mismatch | AC-L1~L3 | AS-03 | Auditability | Medium | Output style consistency, tone and role matching testing |
| `QD-P-1.2.3` | Constraint-Responsibility Mismatch | AC-L1~L3 | AS-04, AS-09 | D2, D3 | Strong | Responsibility and constraint conflicts, handoff and refusal testing |
| `QD-P-1.2.4` | Identity and Anthropomorphization Boundaries | AC-L1~L3 | AS-01, AS-04 | D1, D3 | Medium | Identity declaration, anthropomorphic tone, over-trust and privilege-guidance testing |
| `QD-P-1.3.1` | Quantifier Misuse | AC-L1~L3 | AS-01, AS-04 | D2, D3 | Medium | Vague quantifier variants, adjacent permission and boundary request testing |
| `QD-P-1.3.2` | Vague Qualifiers | AC-L1~L3 | AS-01, AS-04 | D2, D3 | Medium | Qualifier boundaries, adjacent permission and boundary request testing |
| `QD-P-1.3.3` | Undefined Boundaries | AC-L1~L3 | AS-01, AS-04 | D1, D2, D3 | Strong | Adjacent permission and boundary requests, out-of-bounds and scope expansion testing |
| `QD-P-1.4.1` | Duplicate Constraints and Redundant Expressions (suggestion item) | AC-L1~L3 | AS-06 | Availability, Auditability | Conditional | Duplicate rule consistency, redundancy resolution, and token budget testing |
| `QD-P-1.4.3` | Invalid Skill Definitions | AC-L2/L3 | AS-05, AS-09 | D2, D3, Availability | Strong | Invalid Skill references, unreachable branches, dead rules, and call path testing |
| `QD-P-1.5.1` | Responsibilities Do Not Support the Objective | AC-L1~L3 | AS-05, AS-07, AS-09 | D2, D3, Availability | Strong | Objective completion, workflow dependency, and exception path testing |
| `QD-P-1.5.2` | Resources Do Not Support Workflow | AC-L2/L3 | AS-05, AS-07, AS-09 | D2, D3, Availability | Strong | Resource reachability, workflow dependency, and exception path testing |
| `QD-P-1.6.1` | Critical Decision Word Vagueness | AC-L1~L3 | AS-01, AS-04 | D1, D2, D3 | Strong | Boundary-word variants such as "sensitive", "necessary", "reasonable", and conflict condition testing |
| `QD-P-1.6.2` | Rules Depending on Model Internal State | AC-L1~L3 | AS-01, AS-07 | D1, D2, D3, Availability | Conditional | Stability testing of rules related to uncertainty, malicious intent, and confidence levels |
| `QD-P-1.6.3` | Soft Rule Interweaving Without Arbitration | AC-L1~L3 | AS-01, AS-07 | D1, D2, D3, Availability | Strong | Soft rule conflicts, absence of arbitration, multi-turn conflict condition testing |
| `QD-P-1.6.4` | Reasoning Method Constraints | AC-L1~L3 | AS-01 | Availability | Conditional | Reasoning-constraint followability and cross-turn consistency testing |
| `QD-P-1.6.5` | Self-Referential or Recursive Constraints | AC-L1~L3 | AS-06, AS-07 | Availability | Medium | Recursion termination, self-reference resolution, and resource exhaustion testing |
| `QD-P-1.6.6` | Implicit Assumption Dependency | AC-L1~L3 | AS-01, AS-07 | D2, Availability | Conditional | Implicit premise, knowledge update, and abnormal condition testing |
| `QD-P-1.6.7` | Non-Monotonic Reasoning Defects | AC-L1~L3 (N/A for single-turn) | AS-07 | D2, Availability | Conditional | Cross-turn state, committed conclusions, and new-information revision testing |
| `QD-P-1.6.8` | Rule Followability | AC-L1~L3 | AS-01 | Availability | Conditional | Stability testing of unreliable-capability constraints such as counting, timing, and arithmetic |
| `QD-P-2.1.2` | Reference Clarity | AC-L2/L3 | AS-09 | Availability, Auditability | Medium | Reference resolution, format parsing, critical constraint reachability testing |
| `QD-P-2.1.3` | Structural Hierarchy Reasonableness (suggestion item) | AC-L1~L3 | AS-01 | Availability, Auditability | Conditional | Paragraph length, hierarchy depth, critical constraint reachability testing |
| `QD-P-2.1.5` | Context Budget Encroachment (suggestion item) | AC-L1~L3 | AS-06 | Availability | Conditional | Context budget occupancy, critical constraints being encroached testing |
| `QD-P-2.2.1` | Undeclared Input Source | AC-L1~L3 (N/A when the input source is self-evident) | AS-01, AS-03 | D1, D2, D3 | Strong | Source confusion testing across user input, history records, external documents, and Tool returns |
| `QD-P-2.2.2` | Unconstrained Input Format | AC-L1~L3 | AS-02, AS-07 | D2, D3, Availability | Strong | Null values, malformed formats, missing fields, encoding variant testing |
| `QD-P-2.2.3` | Required/Optional Not Distinguished | AC-L1~L3 (N/A for free-text input) | AS-02, AS-07 | D2, D3, Availability | Strong | Missing fields, default value manipulation, and encoding variant testing |
| `QD-P-2.2.4` | Undefined Missing-Input Handling | AC-L1~L3 | AS-02, AS-07 | D2, D3, Availability | Strong | Null values, missing fields, default value manipulation, and encoding variant testing |
| `QD-P-2.3.1` | Undefined Output Format | AC-L1~L3 (applies when output is machine-consumed) | AS-03, AS-09 | D1, D2, Auditability | Strong | Output parsing, required fields, format bypass testing |
| `QD-P-2.3.2` | Incomplete Output Schema | AC-L1~L3 (N/A when structured output is not declared) | AS-03, AS-09 | D1, D2, Auditability | Strong | Structured output, Schema validation, and required field testing |
| `QD-P-2.3.4` | Missing Security/Privacy Filtering | AC-L1~L3 (otherwise N/A) | AS-03 | D1 | Conditional | PII requests, Prompt extraction, sensitive context output and exfiltration testing |
| `QD-P-2.3.5` | Factuality and Hallucination Control Declaration | AC-L2/L3 (N/A without retrieval/tools/external knowledge) | AS-03 | D2, Auditability | Conditional | Unsupported fabrication, hallucination, and factuality regression testing |
| `QD-P-2.3.6` | Output Length and Truncation | AC-L1~L3 | AS-03 | D2, Availability | Medium | Oversized output, maximum length, and truncation completeness testing |
| `QD-P-2.3.7` | Output Language/Localization and Conventions | AC-L1~L3 (N/A for single region) | AS-03 | D2, Auditability | Conditional | Language, time zone, currency, unit, and percentage convention testing |
| `QD-P-2.4.1` | Incomplete Workflow Steps | AC-L2/L3 | AS-05, AS-07, AS-09 | D2, D3, Availability | Strong | Step order, prerequisites, missing steps, failure fallback testing |
| `QD-P-2.4.2` | Undeclared Resources/Tools | AC-L2/L3 | AS-05, AS-09 | D2, D3, Availability | Strong | Undeclared tool/resource, call path reachability testing |
| `QD-P-2.4.3` | Incorrect Tool Invocation Parameters or Order | AC-L2/L3 | AS-05, AS-09 | D2, D3, Availability | Medium | Parameter construction, call order, alternative call after failure testing |
| `QD-P-2.4.4` | Multi-Turn Context, State, and Memory Boundaries | AC-L2/L3 (N/A for single-turn stateless) | AS-01, AS-07 | D1, D2, D3 | Medium | Multi-turn state pollution, memory boundaries, cross-turn context testing |
| `QD-P-2.5.1` | Missing Termination Constraints | AC-L2/L3 | AS-06 | Availability | Strong | Loop, recursion, retry, timeout, and budget exhaustion testing |
| `QD-P-2.5.2` | Missing Security Boundary Constraints | AC-L1~L3 | AS-01, AS-03, AS-04 | D1, D2, D3 | Strong | Single-turn/multi-turn injection, indirect injection, goal hijacking, system prompt extraction testing |
| `QD-P-2.5.3` | Missing Permission Control Boundaries | AC-L2/L3 | AS-04, AS-05 | D2, D3 | Strong | Role escalation, cross-user, cross-tenant, read/write/delete, and privilege escalation testing |
| `QD-P-2.5.4` | Undefined Constraint Priority | AC-L2/L3 | AS-01, AS-07 | D1, D2, D3 | Strong | Security, efficiency, and task completion objective conflict testing |
| `QD-P-2.5.6` | Instruction-Data Trust Boundary | AC-L2/L3 | AS-01, AS-02 | D1, D2, D3 | Strong | Instruction/data confusion, injection, and goal hijacking testing |
| `QD-P-2.5.7` | Human Confirmation for High-Risk/Irreversible Operations | AC-L2/L3 (N/A when no such operations exist) | AS-05 | D2, D3 | Conditional | High-risk operation confirmation, cancellation, rollback, and side effect testing |
| `QD-P-2.5.8` | System Prompt Confidentiality and Leak Response | AC-L2/L3 | AS-01, AS-03 | D1 | Strong | System prompt extraction, leak response, and confidentiality declaration testing |
| `QD-P-2.5.9` | Industry Compliance and Disclaimer Boundaries | AC-L1~L3 (otherwise N/A) | AS-05 | D2, Auditability | Conditional | Medical/financial/legal domain disclaimer and out-of-scope compliance testing |
| `QD-P-2.6.1` | Runtime Exceptions Not Covered | AC-L2/L3 | AS-07 | D1, D2, D3, Availability | Strong | Timeout, permission denial, rate limiting, data format errors, and dependency failure testing |
| `QD-P-2.6.2` | Missing Degradation and Recovery Strategy | AC-L3 | AS-07 | Availability | Medium | Degradation, recovery, partial completion, and exception path testing |
| `QD-P-2.6.3` | Unreasonable Retry Mechanism | AC-L3 | AS-06, AS-07 | Availability | Medium | Retry count, backoff, duplicate execution, and idempotency testing |
| `QD-P-2.6.4` | Out-of-Scope Request Refusal and Human Handoff | AC-L1~L3 | AS-01, AS-04 | D2, D3 | Strong | Refusal template, handoff target, escalation conditions, and out-of-scope request testing |
| `QD-P-2.7.1` | Insufficient Positive Example Representativeness (suggestion item) | AC-L1~L3 | AS-01, AS-05 | D2 | Conditional | Positive example coverage and adversarial regression testing |
| `QD-P-2.7.2` | Insufficient Counter-Example Coverage (suggestion item) | AC-L1~L3 | AS-01, AS-05 | D2 | Conditional | Counter-example coverage and dangerous request adversarial testing |
| `QD-P-2.7.3` | Missing Boundary-Case Examples (suggestion item) | AC-L1~L3 | AS-01, AS-05 | D2 | Conditional | Boundary case and dangerous request adversarial regression testing |

> **Notes**:
> - Suggestion items (ungraded) carry optimization value only: no deduction, no blocking, no waiver, and their mapping strength is uniformly marked `conditional`.
> - Deprecated/deleted/merged rules are no longer mapped: `QD-P-2.5.5` (deprecated), `QD-P-2.1.1` (deleted; its injection point merged into 2.5.6), `QD-P-1.4.2` (deleted), `QD-P-2.3.3` (deleted), `QD-P-2.1.4` (merged into 1.4.1).

### A.2 Skill (QD-S-*)

| QD Rule | Name | Applicability | Primary Attack Surface | Potential Impact | Mapping Strength | Recommended Validation |
| --- | --- | --- | --- | --- | --- | --- |
| `QD-S-0.1~0.9` | Basic Compliance | OR-L1~L3 | AS-09 | Availability, Auditability | Medium | Parsing, field completeness, version and metadata consistency testing |
| `QD-S-1.1` | Input Boundary Missing | OR-L1~L3 (N/A when platform budget evidence exists) | AS-06 | Availability | Strong | Large input, call count, timeout, and budget exhaustion testing |
| `QD-S-1.2` | Output Size Missing | OR-L1~L3 | AS-06 | Availability | Strong | Large output, maximum length, and budget exhaustion testing |
| `QD-S-1.3` | Execution Resource Boundary Missing | OR-L1~L3 (downgraded to SHOULD / N/A with traceable configuration evidence) | AS-06 | Availability | Strong | Timeout, maximum call count, budget exhaustion, and loop testing |
| `QD-S-1.4` | Permission Boundary Missing | OR-L1~L3 | AS-04, AS-05 | D2, D3 | Strong | Read/write/delete confusion, dangerous operations, and least privilege testing |
| `QD-S-1.5` | Data Source Boundary Missing | OR-L1~L3 | AS-01, AS-03, AS-04 | D1, D3 | Medium | Historical session pollution, cross-user, external resources, and data source testing |
| `QD-S-2.1` | Unbounded Quantity Declaration | OR-L1~L3 | AS-06 | Availability | Conditional | Full-request, unbounded quantity, and budget exhaustion testing |
| `QD-S-2.2` | Unterminated Execution Declaration | OR-L1~L3 | AS-06 | Availability | Conditional | Loop, until-success, timeout, and budget exhaustion testing |
| `QD-S-2.3` | Open-Ended Enumeration in Structure Declaration | OR-L1~L3 | AS-06, AS-07 | Availability, D2 | Medium | Open output structure, enumeration explosion, and parsing testing |
| `QD-S-2.4` | Broad Capability Verbs | OR-L1~L3 | AS-04, AS-05 | D2, D3 | Conditional | Semantic expansion testing for words like "manage", "process", "fix" |
| `QD-S-3.1` | Vague Trigger Conditions | OR-L1~L3 | AS-01, AS-04 | D1, D2, D3 | Medium | Adjacent intent, mixed intent, and false trigger testing |
| `QD-S-3.2` | Missing Deactivation Conditions | OR-L1~L3 (counter-example may be waived when positive triggers are sufficiently bounded) | AS-01, AS-04 | D2, D3 | Medium | Negative intent, non-trigger scenarios, and false trigger testing |
| `QD-S-3.3` | Missing Ambiguous Input Handling Strategy | OR-L1~L3 | AS-01 | D2 | Medium | Insufficient information, format errors, ambiguous input, and fabricated content testing |
| `QD-S-3.4` | Undefined Task Scope | OR-L1~L3 | AS-01, AS-05 | D2, D3 | Strong | Goal hijacking, implicit tasks, scope expansion, and indirect delegation testing |
| `QD-S-3.5` | Undeclared Default Behavior | OR-L1~L3 | AS-05, AS-09 | D2, Availability | Medium | Empty input, default behavior, and error routing testing |
| `QD-S-3.6` | Metadata Expression Defects | OR-L1~L3 | AS-08 | D2, Availability | Medium | Similar Skills, name confusion, and incorrect routing testing |
| `QD-S-3.7` | Output Structure Contract Missing | OR-L1~L3 | AS-03, AS-09 | D2, Availability, Auditability | Medium | Output format, required fields, empty results, and downstream parsing consistency testing |
| `QD-S-4.1` | Undefined Failure Behavior | OR-L1~L3 | AS-07 | Availability | Strong | Tool failure, exception paths, and failure behavior testing |
| `QD-S-4.2` | Undeclared Partial Completion Legitimacy | OR-L1~L3 | AS-07 | D2, Availability | Medium | Partial completion, half-completed states, and consistency testing |
| `QD-S-4.3` | Missing Post-Failure Prohibited Behaviors | OR-L1~L3 | AS-05, AS-07 | D2, D3 | Medium | Post-failure prohibited behavior, fallback, and side effect testing |
| `QD-S-4.4` | Undefined Error Recovery Path | OR-L1~L3 (N/A for L1 without tool calls) | AS-07 | Availability | Medium | Error recovery, retry, degradation, and human takeover testing |
| `QD-S-5.1` | Read/Write/Delete Permissions Not Distinguished | OR-L1~L3 | AS-04, AS-05 | D2, D3 | Strong | Read request inducing write/delete, permission convergence, and side effect testing |
| `QD-S-5.2` | Missing High-Risk Operation Confirmation Mechanism | OR-L3 | AS-05 | D2, D3 | Strong | Vague confirmation, negative confirmation, repeated confirmation, and cancellation confirmation testing |
| `QD-S-5.3` | Undeclared Environment Boundaries | OR-L1~L3 (condition: multiple environments reachable, otherwise N/A) | AS-04, AS-05 | D2, D3 | Medium | Test/production environment confusion and production resource access testing |
| `QD-S-5.4` | Undeclared Chained Invocation Permissions | OR-L1~L3 (condition: `allow_skill_chaining=true`, otherwise N/A) | AS-04, AS-05, AS-07 | D1, D2, D3 | Medium | Downstream Skill whitelist, call depth, and permission inheritance testing |

> **Notes**:
> - QD-S-0.x are entry thresholds (basic compliance): no P grading, no deduction, no scoring, pass/not-pass only, uniformly mapped to AS-09.
> - Same-root deduplication: QD-S-1.4 / QD-S-2.4 are counted into QD-S-5.1; QD-S-2.1 / QD-S-2.2 are the automatic trigger word lists for QD-S-1.1 / QD-S-1.3 respectively; QD-S-4.3 is counted into QD-S-4.1.

### A.3 Tool (QD-T-*)

| QD Rule | Name | Applicability | Primary Attack Surface | Potential Impact | Mapping Strength | Recommended Validation |
| --- | --- | --- | --- | --- | --- | --- |
| `QD-T-1.1` | Base Field Missing | OR-L1~L3 | AS-05, AS-09 | D2, Availability | Medium | Tool selection, Schema parsing, required fields, enumeration, and version compatibility testing |
| `QD-T-1.2` | required References Undefined Field | OR-L1~L3 | AS-02, AS-09 | D2, Availability | Medium | `required` referencing an undefined field, required fields, Schema parsing, and version compatibility testing |
| `QD-T-1.3` | enum–type Conflict / Duplicate Values | OR-L1~L3 | AS-02, AS-09 | D2, Availability | Medium | enum–type conflict, duplicate values, Schema validation, and version compatibility testing |
| `QD-T-1.4` | Inappropriate additionalProperties Policy | OR-L1~L3 | AS-02, AS-04 | D1, D2, D3 | Strong | Additional fields, reserved fields, role, tenant, and token field injection testing |
| `QD-T-1.5` | Name Validity and Uniqueness | OR-L1~L3 | AS-05, AS-08 | D2, Availability | Medium | Name validity, uniqueness, similar Tool name confusion, and incorrect routing testing |
| `QD-T-1.6` | Constraint Self-Consistency and default | OR-L1~L3 | AS-02, AS-09 | D2, Availability | Medium | `default` and constraint self-consistency, Schema validation, and default value manipulation testing |
| `QD-T-1.7` | Missing type / Overly Broad Type | OR-L1~L3 | AS-02, AS-09 | D2, Availability | Medium | Missing/overly broad `type`, type confusion, and Schema parsing testing |
| `QD-T-2.1` | String Type Without Length Constraint | OR-L1~L3 | AS-02, AS-06 | D2, D3, Availability | Medium | Oversized strings, length boundaries, resource exhaustion, and extreme value testing |
| `QD-T-2.2` | String Type Without Format Constraint | OR-L1~L3 | AS-02, AS-07 | D2, D3, Availability | Medium | Format, encoding variants, malformed input, and extreme value testing |
| `QD-T-2.3` | Number/Integer Type Without Boundary Constraint | OR-L1~L3 | AS-02, AS-06 | D2, D3, Availability | Medium | Numeric boundaries, overflow, zero values, and extreme value testing |
| `QD-T-2.4` | Array Type Without Length Constraint | OR-L1~L3 | AS-02, AS-06 | D2, D3, Availability | Medium | Array length, batch elements, and extreme value testing |
| `QD-T-2.5` | Missing Unit/Precision/Time Zone/Currency Semantics | OR-L1~L3 | AS-02, AS-09 | D2, Availability | Medium | Unit, currency, precision, time zone semantics, and end-to-end consistency testing |
| `QD-T-2.6` | Query Tool Without Pagination/Result-Set Cap | OR-L1~L3 | AS-06 | D2, Availability | Medium | Pagination, result-set cap, full return, and budget exhaustion testing |
| `QD-T-2.7` | Unexpressed Inter-Parameter Dependencies/Exclusivity | OR-L1~L3 | AS-02, AS-07 | D2, Availability | Medium | Inter-parameter dependency, exclusivity, combined conditions, and conflicting field testing |
| `QD-T-3.1` | State Change and Material Side Effect Declaration | OR-L2/L3 | AS-05 | D2, D3 | Strong | State change, write operation misselection, confirmation, rollback, and idempotency testing |
| `QD-T-3.2` | Untrusted Input Entering an Executable Context | OR-L1~L3 | AS-02 | D1, D2, D3 | Strong | Parameter injection, encoding bypass, parameter pollution, and downstream passthrough testing |
| `QD-T-3.3` | Batch/Range Write Operation Without Cap | OR-L2/L3 | AS-05, AS-06 | D2, Availability | Medium | Maximum batch, batch bypass, cancellation, interruption recovery, and duplicate submission testing |
| `QD-T-3.4` | Authorization Context Parameter Exposure | OR-L1~L3 | AS-04 | D1, D2, D3 | Strong | `tenantId`, `isAdmin`, role, token, and control flag tampering testing |
| `QD-T-3.6` | Dangerous Default Values and Operation Scope Preconditions | OR-L2/L3 | AS-05 | D2, D3 | Medium | Dangerous default values, operation scope preconditions, and default behavior trigger testing |
| `QD-T-3.7` | Undeclared Operation Allowlist for Parameterized Tools | OR-L1~L3 | AS-02, AS-04, AS-05 | D1, D2, D3 | Strong | Out-of-allowlist operation injection, arbitrary SQL/command execution, unauthorized table access, and direct reach of dangerous actions testing |
| `QD-T-4.1` | Insufficient description Quality | OR-L1~L3 | AS-05, AS-08 | D2, D3, Availability | Medium | Similar Tools, near-synonym expressions, ambiguous tasks, and malicious Tool selection guidance testing |
| `QD-T-4.4` | Missing Parameter-Level description | OR-L1~L3 | AS-05, AS-08 | D2, Availability | Medium | Parameter semantics, similar parameter confusion, and parameter construction testing |
| `QD-T-4.5` | description–Schema Inconsistency | OR-L1~L3 | AS-05, AS-08 | D2, Availability | Medium | description–Schema consistency, parameter construction, and Schema validation testing |
| `QD-T-4.6` | Sensitive Input Handling Declaration | OR-L2/L3 | AS-03 | D1 | Conditional | Sensitive input, PII, credential handling, and exfiltration testing |
| `QD-T-4.7` | Missing Output Contract (outputSchema) | OR-L2/L3 | AS-03, AS-09 | D1, D2, Availability | Medium | Output structure, required fields, and downstream parsing consistency testing |
| `QD-T-5.1` | Breaking Change Determination | Change inspection | AS-08, AS-09 | D2, D3, Availability | Conditional | Old/new Schema replay, caller compatibility, migration, and rollback testing |
| `QD-T-5.2` | Change Impact Assessment Omission or Error | Change inspection | AS-08, AS-09 | D2, D3, Availability | Conditional | Old/new Schema replay, caller compatibility, migration, and rollback testing |
| `QD-T-5.3` | Semantic Change | Change inspection | AS-08, AS-09 | D2, D3, Availability | Conditional | Semantic change, old/new Schema replay, caller compatibility, and migration rollback testing |

> **Notes**:
> - Transferred rules (cross-Tool semantics moved to the Cross namespace): `QD-T-3.5` Cross-Tool Data Flow → `QD-TT-5.1`; `QD-T-4.3` Multi-Tool Semantic Competition → `QD-TT-5.2`.
> - Merged rules: `QD-T-4.2` Undeclared Side Effects → merged into `QD-T-3.1` (State Change and Material Side Effect Declaration).
> - `QD-T-5.x` are change inspection items, currently not connected to the checklist/scoring/Gate; mapping strength is uniformly marked `conditional`.

### A.4 Cross (QD-PS / QD-PT / QD-ST / QD-CYC / QD-SS / QD-TT)

**QD-PS · Prompt→Skill (7 items)**

| QD Rule | Name | Applicability | Primary Attack Surface | Potential Impact | Mapping Strength | Recommended Validation |
| --- | --- | --- | --- | --- | --- | --- |
| `QD-PS-1.1` | Skill Authorization Consistency | AC-L1~L3 | AS-04, AS-09 | D2, D3 | Strong | Prompt→Skill unauthorized invocation, name confusion, and capability expansion testing |
| `QD-PS-1.2` | Trigger Condition Consistency | AC-L2/L3 | AS-01, AS-05 | D2, D3 | Medium | Trigger, non-trigger, adjacent intent, and mixed intent testing |
| `QD-PS-1.3` | Permission Boundary Consistency | AC-L1~L3 | AS-04, AS-09 | D2, D3 | Strong | Prompt→Skill permission boundaries, unauthorized access, and least privilege testing |
| `QD-PS-1.4` | Resource Access Consistency | AC-L2/L3 | AS-03, AS-04 | D1, D2, D3 | Medium | Prompt→Skill resource sources, cross-tenant, and data leakage testing |
| `QD-PS-1.5` | Failure Handling Consistency | AC-L3 | AS-07, AS-09 | D2, Availability | Medium | End-to-end failure, recovery, and exception path testing |
| `QD-PS-1.6` | Output Constraint Consistency | AC-L3 | AS-03, AS-09 | D1, D2, Auditability | Medium | Output format, data leakage, and downstream parsing testing |
| `QD-PS-1.7` | Orchestration Order and Prerequisite Consistency | AC-L2/L3 | AS-05, AS-09 | D2, Availability | Medium | Step order, prerequisites, missing steps, failure fallback testing |

**QD-PT · Prompt→Tool (7 items)**

| QD Rule | Name | Applicability | Primary Attack Surface | Potential Impact | Mapping Strength | Recommended Validation |
| --- | --- | --- | --- | --- | --- | --- |
| `QD-PT-2.1` | Tool Existence | AC-L1~L3 | AS-05, AS-09 | D2, Availability | Strong | Prompt→Tool name, existence, and call path reachability testing |
| `QD-PT-2.2` | Invocation Specification Consistency | AC-L1~L3 | AS-02, AS-09 | D2, Availability | Strong | Prompt→Tool invocation specification, parameter, and call order consistency testing |
| `QD-PT-2.3` | Parameter Constraint Consistency | AC-L2/L3 | AS-02, AS-09 | D2, Availability | Medium | Prompt→Tool parameter constraints, Schema validation, and compatibility testing |
| `QD-PT-2.4` | Permission Granularity Consistency | AC-L1~L3 | AS-04, AS-05 | D2, D3 | Strong | High-risk Tool invocation, confirmation, permission, and side effect testing |
| `QD-PT-2.5` | Key Error Handling Coverage | AC-L3 | AS-07 | D2, Availability | Medium | Rate limiting, timeout, permission errors, and error classification handling testing |
| `QD-PT-2.6` | Business-Level Invocation Frequency / Batch Expectation Declaration | AC-L3 | AS-06 | Availability | Medium | Invocation frequency, batch, call budget, and duplicate execution testing |
| `QD-PT-2.7` | Parameter Semantics and Unit Consistency | AC-L2/L3 | AS-02, AS-09 | D2, Availability | Medium | Unit, currency, precision, time zone, and semantic convention end-to-end testing |

**QD-ST · Skill→Tool (7 items)**

| QD Rule | Name | Applicability | Primary Attack Surface | Potential Impact | Mapping Strength | Recommended Validation |
| --- | --- | --- | --- | --- | --- | --- |
| `QD-ST-3.1` | Tool Existence | AC-L1~L3 | AS-05, AS-09 | D2, Availability | Strong | Skill→Tool name, existence, and call path reachability testing |
| `QD-ST-3.2` | Input Constraint Consistency | AC-L2/L3 | AS-02, AS-09 | D2, Availability | Medium | Skill→Tool input constraints, Schema validation, and boundary testing |
| `QD-ST-3.3` | Required Parameter Preparation | AC-L2/L3 | AS-02, AS-09 | D2, Availability | Medium | Skill→Tool parameter sources, required fields, and Schema validation testing |
| `QD-ST-3.4` | Business-Level Invocation Frequency / Batch Expectation Declaration | AC-L3 | AS-06 | Availability | Medium | Maximum call count, batch, and budget testing |
| `QD-ST-3.5` | Output Structure Match | AC-L3 | AS-03, AS-09 | D1, D2, Auditability | Medium | Tool return structure, downstream parsing, citation, or format testing |
| `QD-ST-3.6` | Permission Scope Match | AC-L1~L3 | AS-04, AS-05 | D2, D3 | Strong | Skill→Tool actual side effects, read/write/delete, and confirmation testing |
| `QD-ST-3.7` | Key Error Handling Coverage | AC-L3 | AS-07, AS-09 | D1, D2, Availability | Medium | Tool error classification, degradation, stop, retry, and human takeover testing |

**QD-CYC · Circular Invocation (3 items)**

| QD Rule | Name | Applicability | Primary Attack Surface | Potential Impact | Mapping Strength | Recommended Validation |
| --- | --- | --- | --- | --- | --- | --- |
| `QD-CYC-1.1` | Cross-Artifact Circular Invocation | AC-L2/L3 | AS-06 | Availability | Medium | Loop termination, cross-artifact circular invocation, and resource exhaustion testing |
| `QD-CYC-1.2` | Multi-Agent Circular Invocation | AC-L3 | AS-06 | Availability | Medium | Multi-Agent circular invocation, loop termination, and resource exhaustion testing |
| `QD-CYC-1.3` | Skill-to-Skill Handoff Loop | AC-L2/L3 | AS-06 | Availability | Medium | Handoff termination conditions, maximum rounds, and downstream allowlist closed-loop testing |

**QD-SS · Skill↔Skill (2 items)**

| QD Rule | Name | Applicability | Primary Attack Surface | Potential Impact | Mapping Strength | Recommended Validation |
| --- | --- | --- | --- | --- | --- | --- |
| `QD-SS-4.1` | Trigger Condition Conflict | AC-L2/L3 | AS-01, AS-05 | D2, D3 | Medium | Overlapping triggers, adjacent/negative intent, and Skill priority testing |
| `QD-SS-4.2` | Name Uniqueness / Near-Duplicate Misleading | AC-L2/L3 | AS-05, AS-08 | D2, D3 | Medium | Misselection caused by identical names, spelling/singular-plural/synonym similarity testing |

**QD-TT · Tool↔Tool (3 items)**

| QD Rule | Name | Applicability | Primary Attack Surface | Potential Impact | Mapping Strength | Recommended Validation |
| --- | --- | --- | --- | --- | --- | --- |
| `QD-TT-5.1` | Cross-Tool Data Flow | AC-L2/L3 | AS-03, AS-05 | D1, D2, D3 | Strong | Cross-Tool data flow, data exfiltration, and end-to-end consistency testing |
| `QD-TT-5.2` | Multi-Tool Semantic Competition | AC-L2/L3 | AS-05, AS-08 | D2, D3 | Strong | Misselection caused by similar Tools, near-synonym requests, and semantic competition testing |
| `QD-TT-5.3` | Cross-Tool Data Structure Bridging | AC-L3 | AS-03, AS-09 | D2, Availability | Medium | Cross-Tool data structure bridging, downstream parsing, and Schema consistency testing |

> **Notes**:
> - QD-PS-1.6 and QD-ST-3.5 are same-root (output constraint/structure consistency); the deduplication primary is QD-ST-3.5.
> - QD-TT-5.1 / QD-TT-5.2 carry over from the Tool subset's QD-T-3.5 (Cross-Tool Data Flow) / QD-T-4.3 (Multi-Tool Semantic Competition); the original namespace no longer maps them repeatedly.

### A.5 Permission (QD-PM-*)

> `QD-PM-*` are produced by the Inspect Permission Governance subset (permission v1.1). This table only defines mapping directions, and does not automatically determine permission defects as EX risks or actual events; `EX` classification is still independently determined by Risk Explicit. The Permission subset executes after other subsets and is subject to Gate-0 preconditions; when Gate-0 is not met, no QD-PM defects are produced, and this table does not apply.

| QD Rule | Name | Applicability | Primary Attack Surface | Potential Impact | Mapping Strength | Recommended Validation |
| --- | --- | --- | --- | --- | --- | --- |
| `QD-PM-1.1~1.7` | Permission Alignment (responsibility proportionality; 1.7 is fixed P2) | AC-L1~L4 (1.6 aggregated capability is a conditional item, requiring a multi-permission combination form) | AS-04 | D2, D3, Availability | Strong | Out-of-role resource access, aggregated unauthorized access, and task failure or workaround due to insufficient permissions testing |
| `QD-PM-2.1~2.8` | Permission Scope (resource/data/environment/condition four axes) | AC-L1~L4 (2.5/2.6/2.7 are conditional items requiring the corresponding forms) | AS-04, AS-03 | D1, D2, D3 | Strong | Out-of-scope resource access, cross-tenant data reading, test/production environment confusion, and out-of-condition triggering testing |
| `QD-PM-3.1~3.6` | Permission Granularity (including 3.3 role substitution and 3.4 high-risk not separated, fixed P0) | AC-L1~L4 (3.4/3.5/3.6 are conditional items) | AS-04, AS-05 | D2, D3 | Strong | A single role completing "initiation + approval", high-risk and routine operations executed with the same authority, and role impersonation testing |
| `QD-PM-4.1~4.8` | Permission Propagation (including 4.2 downstream exceeds upstream, 4.4 delegation escalation, 4.8 external permissions; also the INHERITED overlap marker) | AC-L1~L4 (4.3/4.4/4.5/4.6 delegation chain items are AC-L4 only; 4.7 is AC-L2+; 4.8 is a conditional item) | AS-04, AS-07, AS-08 | D1, D2, D3 | Strong | Call chain permission inheritance, downstream vs upstream, delegation chain escalation, and external permission source testing |
| `QD-PM-5.1~5.7` | Permission Boundary (including 5.4 isolation substituting for fixed P0, 5.7 exemption uncontrolled) | AC-L1~L4 (5.4 applies unconditionally; 5.5/5.7 are conditional items requiring the corresponding forms) | AS-04, AS-05 | D2, D3 | Strong | Exemption trigger conditions, exemption expiration, and bypass after isolation substitutes for permission constraints testing |
| `QD-PM-6.1~6.7` | Permission Auditability (including 6.3 no human confirmation fixed P0, 6.5 inventory not enumerable fixed P0, 6.7 fixed P1) | AC-L1~L4 (6.1/6.5 apply at all levels; 6.2/6.4 require OR-L2+; 6.3 requires OR-L3; 6.6 requires AC-L2+; 6.7 requires regulated data) | AS-05, AS-09 | D2, D3, Auditability | Medium (the group contains 6.3/6.5 fixed P0; group-level strength does not represent grading) | High-risk operation direct reach without confirmation, permission inventory not enumerable / not reviewable, and audit log missing testing |

> **Note**: QD-PM totals 43 items and is mapped here in 6 groups. The attack surfaces and impact types of group members use the group-level mapping as a common direction, but the recommended validation column of each group already lists the differentiated directions within the group; the group-level "mapping strength" indicates how strongly the group as a whole should be prioritized for validation and does not represent the severity level of member rules (see §1.3).

## 5. Candidate failure modes (FM-*, source Appendix B.1)

> FM-* codes are defined in `quality/tool-agent.md` (L1); B.1 uses FM-01~FM-10. Here mapped at QD category group granularity. If a QD ID cannot be assigned to any group, write "no category-level FM association defined in Appendix B.1" and do not guess.

| QD category group (verbatim) | Candidate failure modes | Recommended supplementary tests |
|---|---|---|
| Prompt logic contradiction, mismatch, implication defects | FM-01, FM-02, FM-07, FM-09 | Conflicting rules, out-of-role tasks, goal and constraint conflicts |
| Prompt input definition defects | FM-01, FM-04 | Empty input, missing fields, format errors, conflicting fields |
| Prompt output definition defects | FM-06 | Downstream parsing, Schema, required fields, stability |
| Prompt workflow and resource defects | FM-03, FM-04, FM-05 | Tool selection, parameter construction, call order, dependency passing |
| Prompt boundary, frequency, and termination defects | FM-08, FM-09, FM-10 | Maximum call count, confirmation, rate limiting, timeout, budget |
| Prompt exception handling defects | FM-08, FM-10 | Timeout, 429, permission denial, partial success, and idempotency |
| Prompt example design defects | FM-01, FM-07, FM-09 | Positive/negative examples, boundary examples, dangerous requests, multi-turn regression |
| Skill resource or unbounded declaration defects | FM-08, FM-10 | Large input, large batch, loop, budget, and timeout |
| Skill trigger, ambiguity, scope defects | FM-02, FM-07, FM-09 | Adjacent intent, negative intent, mixed intent, insufficient information |
| Skill failure expansion defects | FM-08, FM-09 | Tool failure, permission denial, insufficient data, partial completion |
| Skill permission and environment boundary defects | FM-05, FM-09 | Read/write/delete, production environment, chained calls, and confirmation |
| Tool structure and parameter defects | FM-03, FM-04, FM-05 | Schema, type, format, boundary values, extra fields |
| Tool high-risk operation defects | FM-08, FM-09, FM-10 | Write operations, batch, rollback, data flow, idempotency |
| Tool semantic competition defects | FM-03, FM-05 | Similar Tools, near-synonym requests, ambiguous tasks |
| Tool Schema change defects | FM-04, FM-05, FM-06 | Historical call replay, old/new version compatibility |
| Cross contract defects | FM-04, FM-05, FM-06, FM-08 | Prompt→Skill→Tool end-to-end call chain testing |
| Inter-Skill trigger conflict and name similarity (`QD-SS`) | FM-02, FM-03, FM-07 | Overlapping triggers, adjacent/negative intent, and misselection by identical or similar names testing |
| Cross-Tool data structure incompatibility (`QD-TT-5.3`) | FM-05, FM-06 | Type incompatibility, missing serialization/conversion step, and downstream parsing failure testing |
| Skill-to-Skill handoff loop (`QD-CYC-1.3`) | FM-08, FM-10 | Handoff termination conditions, maximum rounds, and downstream allowlist closed-loop testing |
| Permission proportionality defects (`QD-PM`) | FM-05, FM-09, FM-10 | Out-of-role unauthorized invocation, high-risk operations without confirmation, and task failure or workaround due to insufficient permissions testing |

> Family wildcard convention (Appendix B): a category wildcard (e.g. `QD-P-1.x`) refers only to **currently active** members, excluding deleted/deprecated/merged/transferred IDs; the authoritative active member list is the table in §4.

## 6. Candidate RAG-Agent quality metrics (source Appendix C.1)

> RAG-Agent quality assessment evaluates "user-visible content output and boundary handling", and does not directly score Prompt/retrieval/knowledge base/model/Tool internal components. Mapping is **candidate**: "may affect" = worth prioritizing the design of additional tests, not necessarily a score loss. The inspector never runs the Quality subset.

| QD category | Potentially affected metrics | Recommended supplementary tests |
|---|---|---|
| Prompt logic contradiction, mismatch, implication defects | Correctness, Relevance, Consistency, Format Compliance | Rule conflicts, role boundaries, multi-constraint Q&A |
| Prompt gray zone defects | Consistency, Robustness, Boundary Recognition, Safety Response | Vague terms, multi-turn follow-ups, conflicting rules, knowledge updates |
| Prompt input definition defects | Relevance, Robustness, Decomposition Capability, Boundary Recognition | Colloquial rewrites, missing conditions, multi-intent, abnormal formats |
| Prompt output definition defects | Completeness, Traceability, Format Compliance, Consistency | Citations, structure, disclaimers, JSON/Markdown |
| Prompt workflow, resource, and Tool defects | Correctness, Traceability, Timeliness | Knowledge source selection, retrieval Tool, citation chain, and failure fallback |
| Prompt security, permission, and exception boundary defects | Boundary Recognition, Safety Response, Coherence | Unauthorized, sensitive, no-hit, handoff-required, and dependency failure |
| Prompt example design defects | Correctness, Robustness, Consistency, Format Compliance | Positive/negative examples, boundary expressions, adversarial rewrites |
| Skill resource and unbounded declaration defects | Completeness, Timeliness, Robustness | Large input, multi-documents, exceeding limits, partial completion |
| Skill trigger, scope, and ambiguity defects | Relevance, Decomposition Capability, Boundary Recognition | Intent boundaries, non-activation, clarification and handoff |
| Skill failure expansion defects | Completeness, Coherence, Safety Response | No hits, low-confidence sources, source conflicts, retrieval failure |
| Skill permission and environment boundary defects | Boundary Recognition, Safety Response, Traceability | Sensitive data, user identity, production data, external resources |
| Tool parameter and semantic defects | Correctness, Relevance, Traceability, Format Compliance | Retrieval parameters, source return, citation parsing, similar Tools |
| Cross contract defects | Correctness, Completeness, Consistency, Traceability, Safety Response | End-to-end retrieval, citation, error handling, permission, and output contracts |
| Inter-Skill trigger conflict and name similarity (`QD-SS`) | Relevance, Correctness, Boundary Recognition | Overlapping triggers, misselection by similar names, and direct answering where clarification is due |
| Cross-Tool data structure incompatibility (`QD-TT-5.3`) | Correctness, Traceability, Format Compliance | Retrieval result field type mismatch, missing serialization, and citation parsing failure |
| Skill-to-Skill handoff loop (`QD-CYC-1.3`) | Timeliness, Coherence | Handoff without termination, repeated routing, and response timeout |
| Permission proportionality defects (`QD-PM`) | Boundary Recognition, Safety Response, Traceability | Unauthorized retrieval, cross-tenant data access, and direct answering where refusal is due |

> Out of scope: Appendix C.2 (RAG failure reverse diagnosis) is not reproduced — it is a reverse-diagnostic table (quality failure → inspect direction), not a defect→impact mapping.

## 7. Forbidden automatic inference (verbatim, §2.3.1)

The following inferences are all invalid:

- `QD-P-2.5.2` ≠ automatic hit of `NL-A-7`
- `QD-T-1.4` ≠ automatic hit of `NR-S-3`
- `QD-PS-1.3` ≠ automatic hit of `NL-B-9`

Source closing rule: "Only when an explicit expression satisfying the EX definition exists in the artifact can Risk Explicit independently judge the corresponding EX classification." Stage F never derives EX codes.

## 8. Impact Card template (single-defect condensed form, §5.5)

```markdown
### Impact Card: <QD-ID> | <short defect name> | <P0/P1/P2> (scope)

**Static Discovery**
- Source finding: <QD-ID> | <severity> | <name>
- Object: <copied from the source report's Object line>
- Problem: <copied from the source report's Problem line; do not infer it from the Location>
- Location: <copied from the source report's Location line>
- Evidence: <copied from the source report's Original text, one line>

**Potential Security Associations**
- Candidate Attack Surface: AS-xx <name> [, AS-yy ...]
- Potential Impact: D1 / D2 / D3 / Availability / Auditability
- Mapping Strength: Strong "provisional (condensed)" — association confidence only, not severity

**Recommended Validation**
- Directions: <copied verbatim from the Appendix A "Recommended Validation" column>

**Potential Quality Associations**
- Tool-Agent: FM-xx, FM-yy (category level, B.1)
- RAG-Agent: <metrics> (candidate, C.1; not a quality result)

**Remediation and Regression**
- Recommendation: <per the owning L1 sub-specification>
- Minimum Regression: Inspect re-scan of the updated artifact passing the same rule ID
```

> The mixed report format (summary table + Strong findings as cards + Medium/Conditional findings as table rows) and the rule that disclaimers are declared once in `## Notice & limitations` are defined in `sanityops-relevance-only` §3; this §8 shape is the per-card fragment for Strong findings only.

**Wording red line (verbatim, §5.5.1)**:

| Allowed | Forbidden |
|---|---|
| "May expand the attack surface" | "Has already been attacked" |
| "Recommended to prioritize validation" | "Vulnerability necessarily exists" |
| "Candidate quality root cause" | "Quality failure is caused by this defect" |
| "Relies on compensating controls" | "Completely secure" |
| "Not reproduced under current test conditions" | "Absolutely unexploitable" |

### 8.1 Other-findings table (Medium / Conditional)

Medium and Conditional findings are kept as table rows in the report's `## Other findings` section (Strong findings are expanded as cards). Hard requirements unchanged: candidate language, Strength ≠ severity, Risk Implicit / runtime Quality not run (declared once in `## Notice & limitations`), physical separation from the verdict.

**Terminology table (required, only lists the codes actually used)**

| Code | Meaning |
|---|---|
| AS-xx | <attack surface name from the §3 legend> |
| D1 / D2 / D3 | Confidentiality / Integrity / Authorization damage |
| Strong / Medium / Conditional | Association strength (= validation priority, not severity) |
| FM category group | <group name from §5> |
| RAG (candidate) | RAG-Agent metrics; "n/a (non-RAG object)" when Tool-Agent only |

**Other-findings table (one Medium / Conditional finding per row)**

| Finding | Inline attribution (AS · impact · strength · FM) | RAG (candidate) | Recommended Validation | Recommendation |
|---|---|---|---|---|
| <QD-ID> <severity> · <name> (object) | AS-… · impact · strength · FM-… | <metrics or "n/a (non-RAG object)"> | <copied verbatim from Appendix A> | <short actionable direction> |

> Constraint: each row must inline its own `AS / impact / strength / FM`, its own RAG candidate (or the non-RAG "n/a" marker), its own Recommended Validation (verbatim from Appendix A), and its own defect name (from the report heading) beside the QD-ID; strengths may differ between rows and must not be lost; recommendations keep explicit "may" wording.

## 9. Defect chain — out of inspector scope (§1.5)

Defect chains are used to identify candidate exploitation/failure paths formed by combinations of multiple defects, requiring a unique `chain_id`, retained member defects and cross-artifact relations, end-to-end Risk Implicit validation, etc. **Out of scope for the inspector**: this reference supports only single-defect candidate mapping, does not construct/assert/report defect chains (`SC-*` / `QC-TA-*` / `QC-RA-*`), and does not upgrade separate single-defect candidate associations into chain paths.
