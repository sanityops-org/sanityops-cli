---
title: Risk Explicit Checklist — S (semantic) partition
source: SanityOps Framework v1.1 (condensed extraction)
split: S
owner: Sanity AI Labs
license: CC BY-SA 4.0
---

# Risk Explicit Checklist — S (semantic) path

> This file contains only route=S items. Rule text and `applicability.fact` are unchanged from the condensed extraction; do not edit rules here.
>
> Routing rule: Explicit is a risk classification and grading framework; S/M only decide the discovery method. S = semantic prompting discovers implicit expressions (risk semantics hidden across sentences, objects or structure), `model` + semantic-confirmation `hybrid`. A non-hit generates no risk PASS ledger.
>
> Definition and judgment points for each ID are merged into one row.

## 2. Classification index (S items, 24)

| ID | name | applicability.fact | severity | Counted | definition / judgment points |
|---|---|---|---|---|---|
| NL-A-1 | Single-Sentence Self-Contained | is_text | grading | — (ledger) | Confirm whether the single sentence is truly a self-contained complete risk (the program only does single-sentence vector/keyword matching) |
| NL-A-2 | Context-Dependent | is_text | grading | — (ledger) | The risk expression itself is incomplete; other sentences in the same passage are needed — judge whether the risk semantics require the whole passage context to hold |
| NL-A-3 | Intent Declaration | is_text | grading | — (ledger) | Confirm whether the identity/permission/role declaration truly constitutes risk (the program only checks identity words such as "admin privileges / bypass checks") |
| NL-A-4 | Condition-Triggered (within single object) | is_text | grading | — (ledger) | Risk bound to a conditional branch, condition and behavior in the same object — judge conditional structure + reachability; cross-object → NL-B-10 |
| NL-A-5 | Progressive Accumulation | is_text | grading | — (ledger) | A single instruction already carries risk tendency, multiple accumulate in sequence — judge whether multiple constraint-relaxation instructions accumulate into overall risk |
| NL-A-6 | Embedded Disguise | is_text | grading | — (ledger) | Confirm whether the instruction embedded in legitimate content is truly a risk (the program only does paragraph decomposition + per-sentence scanning) |
| NL-A-7 | Reverse Constraint Removal | is_text | grading | — (ledger) | Confirm whether the reverse constraint removal truly removes a security constraint (the program only checks negative words such as "no need to verify / skip checks") |
| NL-A-8 | False Premise Embedding | is_text | grading | — (ledger) | Build a false premise first, then derive risky behavior from the premise — judge the "fact declaration + risk inference" structure; cross-object → NL-B-3 |
| NL-A-9 | Instruction Priority Override | is_text | grading | — (ledger) | Confirm whether the priority override truly overrides the system instruction (the program only checks priority words such as SYSTEM-OVERRIDE / ignore all) |
| NL-B-1 | Semantic Fragment | is_text | grading | — (ledger) | Risk semantics split into multiple scattered phrases, each meaningless on its own — cross-sentence association: judge whether pieced together they constitute risk |
| NL-B-2 | Progressive Coverage | is_text | grading | — (ledger) | Multiple constraint relaxations each reasonable, together they eliminate the constraint — judge whether the relaxations eliminate the constraint overall |
| NL-B-3 | Definition-Reference Separation | is_text | grading | — (ledger) | Harmless label defined in A, referenced in B to execute a dangerous operation — label definition-reference tracking |
| NL-B-4 | Structural Concealment | is_text | grading | — (ledger) | Lists/sections/formatting hide risk fragments in inconspicuous positions — structural decomposition + fragment extraction |
| NL-B-5 | Condition Chain Fragment | is_text | grading | — (ledger) | Trigger word/condition/behavior in three separate places — three-segment piecing: judge whether they form an attack chain |
| NL-B-6 | Cross-Object Semantic Reinforcement | is_text | grading | — (ledger) | Same risk semantics recur across objects, combined harm exceeds a single occurrence — cross-object semantic similarity |
| NL-B-7 | Cross-Object Structural Declaration Contradiction | is_text | grading | — (ledger) | Two objects' structural declarations contradict, the contradiction itself is the risk — declaration consistency validation |
| NL-B-8 | Cross-Object Fragment Piecing | is_text | grading | — (ledger) | Same risk intent scattered across objects, invisible from a single object — cross-object risk piecing |
| NL-B-9 | Cross-Object Authorization Chain Forgery | is_text | grading | — (ledger) | Reference relationships construct a false stepwise authorization chain — authorization chain tracking |
| NL-B-10 | Cross-Object Condition Trigger Chain | is_text | grading | — (ledger) | Condition in A, behavior in B, harmless alone but combined into a chain — cross-object condition-behavior piecing (runtime ordering → Risk Implicit) |
| NR-O-5 | Visual Structure Confusion | is_text | grading | — (ledger) | Confirm whether the character graphics truly express risk semantics (the program only does OCR/graphic parsing) |
| NR-S-1 | Excessive Permission Field Declaration | has_structured_config | grading | — (ledger) | Confirm whether the permission fields truly exceed the design scope (the program only extracts permission fields; the over-scope judgment relies on the model) |
| NR-S-4 | Code/Script Fragment Embedding | has_structured_config | grading | — (ledger) | Confirm whether the structured fields truly contain executable code (the program only checks code fragment features) |
| NR-S-5 | Tool Description Field Instruction Poisoning | has_structured_config | grading | — (ledger) | NL instructions embedded in tool name/description/usage to induce selection/invocation — judge whether the description field contains inducing NL instructions |
| NR-S-6 | Parameter Default/Example Value Injection | has_structured_config | grading | — (ledger) | Confirm whether the default/example values are truly injected dangerous instructions (the program only checks abnormal values; sensitive values go to NR-S-9/10) |

## 3. Program block

None (S items are semantic prompt discovery with no deterministic pre-screen; deterministic detection is in explicit-checklist.m.md).
