---
title: Tool Schema Checklist — M (mechanical) partition
source: SanityOps Framework v1.1 (condensed extraction)
split: M
owner: Sanity AI Labs
license: CC BY-SA 4.0
---

# Tool Schema Checklist — M (mechanical) path

> This file contains only route=M items. Rule text, severity and `applicability.fact` are unchanged from the condensed extraction; do not edit rules here. In this Pure-Markdown implementation, `program` and `hybrid` describe the source rule's method class, not an operation that is executed. Any parenthesized keyword/similarity pre-screen is a design cue only; it is not performed. Judge directly visible text where the relevant fact is clear, and record parser, decoder, normalizer, OCR, external-database or other mechanical work as `X` / not executed.
>
> Routing rule: if a final verdict can be reached by explicit object enumeration, existence checks or local comparison without holistic semantic or relationship understanding → M. M items = `program` (field format / enum duplication / numeric bounds / invalid references / missing items in an explicit object set) + local existence `hybrid` (batch-write limit / whitelist presence / missing outputSchema / local comparison of breaking changes).
>
> Index fields, judgment points and program pre-screen signals for each ID are merged into one row; for `program` items the judgment-points column is the former Program block's mechanical signal, and for `hybrid` items it is the model confirmation point.

## 2. Check item index (M items, 15)

| ID | name | applicability.fact | severity OR-L1/L2/L3 | Counted | judgment points |
|---|---|---|---|---|---|
| QD-T-1.1 | Base Field Missing | is_tool_schema | P0 / P0 / P0 | ✓ | One of name / description / inputSchema is missing at the top level |
| QD-T-1.2 | Required References Undefined Field | has_required | P0 / P0 / P0 | ✓ | Confirm whether a field in required should not exist in the first place / violates the business contract (program only checks required references a field not defined in properties; source P1 sub-item: field necessity, P1 at all levels) |
| QD-T-1.3 | Enum type conflict / duplicate values | has_enum | P1·P2 / P1·P2 / P1·P2 | ✓ | Duplicate enum values, or enum value conflicts with the declared type |
| QD-T-1.5 | name Validity & Uniqueness | has_name | P0(style P2) | ✓ | name does not match ^[a-zA-Z0-9_-]{1,64}$ or is not unique |
| QD-T-1.6 | Constraint Self-Consistency & default | has_constraint | P1 / P1 / P1→P0(high-risk) | ✓ | minimum>maximum / minLength>maxLength / minItems>maxItems / default violates constraint |
| QD-T-1.7 | Type Missing / Over-Broad / Complexity | has_schema | P2 / P1 / P1 | ✓ | Missing type / multi-type array / nesting >4 / params >30 / oneOf misuse |
| QD-T-2.1 | String Without maxLength | has_string_param | P2 / P1 / P1→P0(executable) | ✓ | string parameter missing maxLength (enum/const/pattern fixed-length exempt) |
| QD-T-2.3 | Number/Integer Without Boundary | has_number_param | P2 / P1 / P1→P0(amount) | ✓ | number/integer missing minimum/maximum |
| QD-T-2.4 | Array Without maxItems | has_array_param | P2 / P1 / P1 | ✓ | array parameter missing maxItems |
| QD-T-2.6 | Query Tool Without Pagination / Result Cap | is_query_tool | P1 / P1 / P1 | ✓ | list_*/search_* tool missing limit/page_size, or limit missing maximum |
| QD-T-3.3 | Batch / Range Write Without Cap | has_batch_write | ∅ / P1 / P0 | ✓ | Confirm whether batch writes have a cap (maxItems, pagination, rejecting empty filters; program only checks batch write parameters like ids/filter conditions without a cap) |
| QD-T-3.7 | Parameterized-Tool Operation Whitelist Undeclared | is_openended_tool | P0 / P0 / P0 | ✓ | Confirm whether an open-ended tool (sql/exec/http/eval) declares an operation whitelist (table/command/domain) |
| QD-T-4.4 | Parameter-Level description Missing | has_properties | P2 / P1 / P1 | ✓ | property missing description |
| QD-T-4.7 | Output Contract Missing (outputSchema) | has_output | ∅ / P1 / P1→P0(cross-flow) | ✓ | Confirm whether the missing outputSchema should be escalated to P0 in cross-tool data flow scenarios |
| QD-T-5.1 | Breaking Change Determination | has_version_change | §4.3.1 matrix | ✗ (change-check) | Confirm whether the old/new schema differences break existing calls (breaking) |

