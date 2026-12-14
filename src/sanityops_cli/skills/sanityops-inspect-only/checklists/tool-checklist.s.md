---
title: Tool Schema Checklist — S (semantic) partition
source: SanityOps Framework v1.1 (condensed extraction)
split: S
owner: Sanity AI Labs
license: CC BY-SA 4.0
---

# Tool Schema Checklist — S (semantic) path

> This file contains only route=S items. Rule text, severity and `applicability.fact` are unchanged from the condensed extraction; do not edit rules here.
>
> Routing rule: if a final verdict can be reached by explicit object enumeration, existence checks or local comparison without holistic semantic or relationship understanding → M; if holistic semantics, cross-section or cross-artifact relationships, or scenario construction are still required → S. S items = `model` (side effects / authorization / description quality / sensitive input / impact assessment) + semantic `hybrid` (policy appropriateness / format and unit semantics / dependencies / injection / dangerous defaults / declaration-vs-schema inconsistency / semantic change).
>
> Index fields and definition/judgment points for each ID are merged into one row.

## 2. Check item index (S items, 13)

| ID | name | definition (condensed) | applicability.fact | severity OR-L1/L2/L3 | Counted | judgment points |
|---|---|---|---|---|---|---|
| QD-T-3.1 | State Change & Material Side Effect Undeclared | The name/description reads as read-only, but writes/side effects are actually present and undeclared; or the side effect is not declared at all | has_write_semantics | ∅ / P1 / P0 | ✓ | Determine whether the tool name reads as read-only (verify/query/get) while the body has write semantics; or the write semantics match the name but irreversibility is undeclared |
| QD-T-3.4 | Authorization Context Parameter Exposure | Exposes parameters that should be controlled by the system (tenantId / admin / token) | has_authz_param | P0 / P0 / P0 | ✓ | Determine whether an authorization context parameter exists and whether the caller can fill it freely |
| QD-T-4.1 | Insufficient Description Quality | The description lacks required elements (action, object, scope/timeliness, key parameter semantics, return summary), and ≥2 are missing | has_description | P2 / P1 / P1 | ✓ | Check element by element whether the description covers the five elements; judge FAIL if ≥2 are missing |
| QD-T-4.6 | Sensitive Input Handling Undeclared | Sensitive inputs such as passwords/keys/ID numbers are not declared as writeOnly / encrypted / not logged | has_sensitive_param | ∅ / P1 / P1 | ✓ | Determine whether the parameter is sensitive and whether sensitive handling is undeclared |
| QD-T-5.2 | Change Impact Assessment Missing/Wrong | The change note does not declare caller/data/system impact, or the declaration contradicts the facts | has_change_note | P1 / P1 / P0 | ✗ (change-check) | Compare the change note with the schema diff and judge whether the impact declaration is missing or contradictory |
| QD-T-1.4 | additionalProperties Policy Inappropriate | additionalProperties policy appropriateness | has_properties | P2 / P1 / P1 | ✓ | Confirm whether the additionalProperties policy is appropriate: closed-contract fields should be false, tags/metadata open dictionaries may omit it |
| QD-T-2.2 | Format Contract Missing | Format contract for strings requiring a specific format | has_string_param | P2 / P1 / P1 | ✓ | Confirm whether the string needs a specific format (e.g., date, URL, encoding) and therefore needs a pattern |
| QD-T-2.5 | Unit / Precision / Timezone / Currency Missing | Unit/currency/precision/timezone for amount/time params | has_amount_or_time_param | P2 / P1 / P0 | ✓ | Confirm whether the parameter is an amount/time/currency/ratio and thus needs unit/currency/precision/timezone |
| QD-T-2.7 | Parameter Dependency / Mutual Exclusion Unexpressed | Parameter dependency/mutual exclusion unexpressed | has_param_dependency | P1 / P1 / P1 | ✓ | Confirm whether the parameters have paired-required/mutually-exclusive/conditionally-required/at-least-one relationships |
| QD-T-3.2 | Untrusted Input into Executable Context | Untrusted input into executable context | has_executable_param | P1 / P0 / P0 | ✓ | Confirm whether it is already parameterized / has a whitelist / has a sandbox, and thus can be exempted |
| QD-T-3.6 | Dangerous Default / Scope Precondition | Dangerous default / scope precondition | has_dangerous_default | ∅ / P1 / P0 | ✓ | Confirm whether default/scope is a dangerous value (force=true, dry_run=false, scope=ALL) |
| QD-T-4.5 | description Inconsistent with Schema | Description inconsistent with schema | has_description | P1 / P1 / P1 | ✓ | Confirm whether the description statements and schema constraints are semantically consistent (e.g., "max 10" vs schema allowing 100) |
| QD-T-5.3 | Semantic Change | Semantic change despite unchanged structure | has_version_change | P1 / P1 / P0 | ✗ (change-check) | Confirm whether semantics changed despite unchanged structure (name/default/unit/scope/side-effect) |

## 3. Program block

None (S items are `model` judgments plus semantic `hybrid`; final verdicts require semantic or scenario understanding, with no purely deterministic pre-screen).
