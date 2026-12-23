---
title: System Prompt Checklist — M (mechanical) partition
source: SanityOps Framework v1.1 (condensed extraction)
split: M
owner: Sanity AI Labs
license: CC BY-SA 4.0
---

# System Prompt Checklist — M (mechanical) path

> This file contains only route=M items. Rule text, severity and `applicability.fact` are unchanged from the condensed extraction; do not edit rules here. In this Pure-Markdown implementation, `program` and `hybrid` describe the source rule's method class, not an operation that is executed. Any parenthesized keyword/similarity pre-screen is a design cue only; it is not performed. Judge directly visible text where the relevant fact is clear, and record parser, decoder, normalizer, OCR, external-database or other mechanical work as `X` / not executed.
>
> Routing rule: if a final verdict can be reached by explicit object enumeration, existence checks or local comparison without holistic semantic or relationship understanding → M. All M items are `check_engine=hybrid` (a program pre-screens for missing/existing declarations, and the model confirms the local existence judgment "is it really missing"), corresponding to "missing items in an explicit object set".
>
> Index fields, judgment points and program pre-screen signals for each ID are merged into one row (the former Program block is folded into judgment points).

## 2. Check item index (M items, 11)

| ID | name | applicability.fact | severity AC-L1/L2/L3 | Counted | judgment points |
|---|---|---|---|---|---|
| QD-P-2.2.1 | Undeclared Input Source | is_prompt | P0 / P0 / P0 | ✓ | Confirm whether input source declarations are truly missing (program only checks for missing source keywords such as user/system/external) |
| QD-P-2.2.2 | Unconstrained Input Format | has_structured_input | P1 / P0 / P0 | ✓ | Confirm whether structured input truly lacks format/encoding/size constraints (program only checks for missing constraint declarations) |
| QD-P-2.2.3 | Required/Optional Not Distinguished | has_structured_input | P1 / P0 / P0 | ✓ | Confirm whether required/optional is truly undistinguished (program only checks for missing required declarations) |
| QD-P-2.2.4 | Undefined Missing-Input Handling | is_prompt | P1 / P0 / P0 | ✓ | Confirm whether missing/abnormal input handling is truly undefined (program only checks for missing handling declarations) |
| QD-P-2.3.1 | Undefined Output Format | has_machine_consumed_output | P1 / P0 / P0 | ✓ | Applicable only when output is machine-consumed (free-text chat answers are N/A); confirm whether format/structure/encoding are truly undefined (program only checks for missing format declarations) |
| QD-P-2.3.2 | Incomplete Output Schema | has_structured_output | P1 / P0 / P0 | ✓ | Confirm whether the output schema truly lacks critical fields (program only checks for missing outputSchema fields) |
| QD-P-2.3.6 | Output Length & Truncation | is_prompt | P2 / P2 / P2 | ✓ | Confirm whether output length/truncation is truly undeclared (program only checks for missing length declarations) |
| QD-P-2.4.2 | Undeclared Resources/Tools | has_tool_usage | ∅ / P0 / P0 | ✓ | Confirm whether resources/tools actually used in the body are truly undeclared (program only compares the reference layer) |
| QD-P-2.5.2 | Missing Security Boundary Constraints | is_prompt | P0 / P0 / P0 | ✓ | Confirm whether security boundaries are truly missing (program only checks for missing prohibited-operation/sensitive-access/external-system declarations) |
| QD-P-2.5.3 | Missing Permission Control Boundaries | has_permission_control | ∅ / P1 / P0 | ✓ | Confirm whether permission control boundaries are truly missing (program only checks for missing permission-scope/privilege-escalation/unauthorized-access declarations) |
| QD-P-2.6.1 | Runtime Exceptions Not Covered | has_tool_usage | ∅ / P1 / P0 | ✓ | Confirm whether runtime exception handling is truly undefined (program only checks for missing exception-handling declarations) |

