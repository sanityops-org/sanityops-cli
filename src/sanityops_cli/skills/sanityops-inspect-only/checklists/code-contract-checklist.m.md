---
title: Code Contract Checklist — M (mechanical) partition
source: SanityOps Framework v1.1 (condensed extraction)
split: M
owner: Sanity AI Labs
license: CC BY-SA 4.0
---

# Code Contract Checklist — M (mechanical) path

> This file contains only route=M items. Rule text, severity and `applicability.fact` are unchanged from the condensed extraction; do not edit rules here. In this Pure-Markdown implementation, `program` and `hybrid` describe the source rule's method class, not an operation that is executed. Any parenthesized keyword/similarity pre-screen is a design cue only; it is not performed. Judge directly visible text where the relevant fact is clear, and record parser, decoder, normalizer, OCR, external-database or other mechanical work as `X` / not executed.
>
> Routing rule: if a final verdict can be reached by explicit object enumeration, existence checks or local comparison without holistic semantic or relationship understanding → M. This domain is lint-type and has no pure-model items; M items = `program` (parsing / references / types / resource release / hardcoding) + local-comparison `hybrid` (language-content match / API version library comparison).
>
> Index fields, judgment points and program pre-screen signals for each ID are merged into one row; for `program` items the judgment-points column is the former Program block's mechanical signal, and for `hybrid` items it is the model confirmation point.

## 2. Check item index (M items, 15)

| ID | name | applicability.fact | severity | Counted | judgment points |
|---|---|---|---|---|---|
| QC-0.1 | Syntax Parsability | has_code_snippet | P0 | ✗ (baseline) | The snippet cannot be parsed as the declared language (syntax error) |
| QC-0.2 | Language Declaration | has_code_snippet | P1 | ✗ (baseline) | The code block lacks a language identifier (e.g., ```python) |
| QC-0.3 | Structural Completeness | has_code_snippet | P1 | ✗ (baseline) | The snippet lacks necessary imports or the function body is truncated by ... (illustrative snippets exempt) |
| QC-0.4 | Fence Integrity | has_code_snippet | P1 | ✗ (baseline) | Code fence open/close mismatch, or the closing fence is swallowed by code content |
| QC-0.5 | Language-Content Mismatch | has_code_snippet | P2 | ✗ (baseline) | Confirm whether the fence-declared language truly mismatches the snippet content syntax (keyword matching is a fuzzy signal and requires semantic verification) |
| QC-1.1 | Undefined Name Reference | has_code_snippet | P1 | ✓ | AST parsing + name resolution: reference to an undefined name |
| QC-1.2 | Invalid Import | has_import | P2 | ✓ | The module referenced by the import statement is not in the standard library/dependency list (dependency list missing → Not Executed) |
| QC-1.3 | Deprecated API Usage | has_api_call | P2 | ✓ | Check against the API version database whether the call is indeed deprecated/removed; record Not Executed when the version database is missing |
| QC-1.4 | Type Mismatch | has_code_snippet | P2 | ✓ | Literal type inference: parameter types are clearly incompatible |
| QC-2.1 | Unclosed File Handle | has_file_handle | P1 | ✓ | open()/plumber.open() without with or close() |
| QC-2.2 | Unreleased Network Connection | has_network_conn | P2 | ✓ | Connection constructor (HTTPSConnection etc.) without a context manager or close() |
| QC-2.3 | Missing Exception Handling | has_high_risk_op | P2 | ✓ | High-risk call (file/network/DB) without a try/except block |
| QC-3.1 | Unused Import | has_import | P2 | ✓ | import extraction vs reference counting: imported but never referenced |
| QC-3.2 | Missing Import | has_code_snippet | P1 | ✓ | reference extraction vs import matching: referenced but not imported |
| QC-3.3 | Hardcoded Demo Value | has_literal | P2 | ✓ | Weak credential/machine-specific value patterns (consecutive digits/xxx/changeme/local path/internal IP) |

