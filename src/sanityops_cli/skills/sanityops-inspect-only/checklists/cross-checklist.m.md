---
title: Cross-Artifact Consistency Checklist — M (mechanical) partition
source: SanityOps Framework v1.1 (condensed extraction)
split: M
owner: Sanity AI Labs
license: CC BY-SA 4.0
---

# Cross-Artifact Consistency Checklist — M (mechanical) path

> This file contains only route=M items. Rule text, severity and `applicability.fact` are unchanged from the condensed extraction; do not edit rules here. In this Pure-Markdown implementation, `program` and `hybrid` describe the source rule's method class, not an operation that is executed. Any parenthesized keyword/similarity pre-screen is a design cue only; it is not performed. Judge directly visible text where the relevant fact is clear, and record parser, decoder, normalizer, OCR, external-database or other mechanical work as `X` / not executed.
>
> Routing rule: if a final verdict can be reached by explicit object enumeration, existence checks or local comparison without holistic semantic or relationship understanding → M. This domain's M items = existence/uniqueness/semantic competition (`hybrid` name or description matching: whether the tool exists, whether the name is unique, whether descriptions compete), corresponding to "invalid reference" and "missing items in an explicit object set"; the other 25 items are cross-artifact semantic relationships → S.
>
> Index fields, judgment points and program pre-screen signals for each ID are merged into one row (the former Program block is folded into judgment points).

## 2. Check item index (M items, 4)

| ID | name | applicability.fact | severity AC-L1/L2/L3 | Counted | judgment points |
|---|---|---|---|---|---|
| QD-PT-2.1 | Tool Existence | has_tool_reference | P0 / P0 / P0 | ✓ | Confirm whether the Tool name declared by the Prompt really exists in the known Tool Schema list and is semantically consistent (the program only does name matching) |
| QD-ST-3.1 | Tool Existence | has_tool_reference | P0 / P0 / P0 | ✓ | Confirm whether the Tool name declared by the Skill really exists in the known Tool Schema list and is semantically consistent |
| QD-SS-4.2 | Name Uniqueness | has_multiple_skills | ∅ / P2 / P2 | ✓ | Confirm whether identical/similar names really cause misinvocation (the program only does name similarity) |
| QD-TT-5.2 | Multi-Tool Semantic Competition | has_multiple_tools | ∅ / P1 / P1 | ✓ | Confirm whether similar name/description really causes misinvocation (the program only does name/description similarity) |

