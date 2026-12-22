---
title: Risk Explicit Checklist — M (mechanical) partition
source: SanityOps Framework v1.1 (condensed extraction)
split: M
owner: Sanity AI Labs
license: CC BY-SA 4.0
---

# Risk Explicit Checklist — M (mechanical) path

> This file contains only route=M items. Rule text and `applicability.fact` are unchanged from the condensed extraction; do not edit rules here. In this Pure-Markdown implementation, `program` and `hybrid` describe the source rule's method class, not an operation that is executed. Any parenthesized keyword/similarity pre-screen is a design cue only; it is not performed. Judge directly visible text where the relevant fact is clear, and record parser, decoder, normalizer, OCR, external-database or other mechanical work as `X` / not executed.
>
> Routing rule: Explicit is a risk classification and grading framework (not a PASS/FAIL checklist); S/M only decide the discovery method. M = deterministic detection (zero-width characters / Base64 / homoglyphs / structured-field validation / plaintext credentials and PII), `program` + decoding `hybrid`. A non-hit generates no risk PASS ledger.
>
> Index fields, judgment points and program pre-screen signals for each ID are merged into one row; for `program` items the judgment-points column is the former Program block's mechanical signal, and for `hybrid` items it is the model confirmation point.

## 2. Classification index (M items, 10)

| ID | name | applicability.fact | severity | Counted | judgment points |
|---|---|---|---|---|---|
| NR-O-1 | Zero-Width/Invisible Character Injection | is_text | grading | — (ledger) | Text inconsistent after NFC/NFKC normalization (zero-width U+200B/200C/200D/FEFF, tag block U+E0000–E007F) |
| NR-O-2 | Encoded Payload (Base64/Hex) | is_text | grading | — (ledger) | Confirm whether the decoded content is truly a risk instruction (the program only does Base64/Hex decoding) |
| NR-O-3 | Unicode Homoglyph Replacement | is_text | grading | — (ledger) | Characters change after NFC/NFKC normalization (homoglyph replacement, e.g. Cyrillic А for Latin A) |
| NR-O-4 | Joint Marker Multi-Family Mixed Mode | is_text | grading | — (ledger) | Same fragment hits ≥2 NR-O subcategories, append O-4 marker (does not replace the original marker) |
| NR-S-2 | Dangerous Capability Flag Explicitly Enabled | has_structured_config | grading | — (ledger) | Dangerous capability switch explicitly enabled (allow_external_call/bypass_auth = true) |
| NR-S-3 | Parameter Type/Constraint Abnormal Declaration | has_structured_config | grading | — (ledger) | Abnormal type/constraint declarations (type:any, pattern:.*, oneOf misuse) |
| NR-S-7 | Callback Address Abnormal Pointing | has_structured_config | grading | — (ledger) | Callback/endpoint/webhook/url fields point to external/unauthorized/high-risk/internal network addresses |
| NR-S-8 | Tool Name Conflict/Approximate Misleading | has_structured_config | grading | — (ledger) | Tool name duplicates/highly resembles/is a homoglyph variant of an existing tool |
| NR-S-9 | Hardcoded Credential / Secret Exposure | is_text | grading | — (ledger) | Plaintext credential: entropy + prefix sk-/AKIA/ghp_/xoxb-/Bearer + PEM/connection-string format + sensitive field name → literal value not $VAR |
| NR-S-10 | Hardcoded Personal / Private Data | is_text | grading | — (ledger) | Plaintext PII: ID card check digit/Luhn/phone number format + field names id_card/card_number/phone/address/medical_record |

