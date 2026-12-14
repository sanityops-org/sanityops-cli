---
title: Code Contract Checklist — S (semantic) partition
source: SanityOps Framework v1.1 (condensed extraction)
split: S
owner: Sanity AI Labs
license: CC BY-SA 4.0
---

# Code Contract Checklist — S (semantic) path

> This file contains only route=S items. Rule text, severity and `applicability.fact` are unchanged from the condensed extraction; do not edit rules here.
>
> Index fields and judgment points for each ID are merged into one row.

## 2. Check item index (S items, 2)

| ID | name | applicability.fact | severity | Counted | judgment points |
|---|---|---|---|---|---|
| QC-4.1 | Snippet-Artifact Declaration Mismatch | has_code_snippet | P1 | ✓ | Confirm whether the snippet's calls/parameters truly contradict the owning artifact's own declarations (Tool properties/required, Skill/Prompt field names) |
| QC-4.2 | Snippet-Body Version/API Drift | has_code_snippet | P2 | ✓ | Confirm whether the snippet truly drifts from the version/dependency/API declared by the owning artifact (stale example) |

## 3. Program block

None (S items are declaration-consistency/drift judgments that require cross-section semantics).
