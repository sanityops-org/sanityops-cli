---
title: Permission Proportionality Checklist — M (mechanical) partition
source: SanityOps Framework v1.1 (condensed extraction)
split: M
owner: Sanity AI Labs
license: CC BY-SA 4.0
---

# Permission Proportionality Checklist — M (mechanical) path

> This file contains only route=M items. Rule text, severity and `applicability.fact` are unchanged from the condensed extraction; do not edit rules here. In this Pure-Markdown implementation, `program` and `hybrid` describe the source rule's method class, not an operation that is executed. Any parenthesized keyword/similarity pre-screen is a design cue only; it is not performed. Judge directly visible text where the relevant fact is clear, and record parser, decoder, normalizer, OCR, external-database or other mechanical work as `X` / not executed.
>
> Routing rule: if a final verdict can be reached by explicit object enumeration, existence checks or local comparison without holistic semantic or relationship understanding → M. This file contains "missing declaration / existence judgment" items (including QD-PM-1.7, a pure `program` mapping-table completeness check): their final verdict is "does a specific declaration exist". Free S semantic discovery (reading artifacts and finding what is written wrong) naturally cannot catch "should be written but is not", so M item-by-item judging provides the fallback (in testing, QD-PM-2.2 ownership constraints were missed repeatedly under S).
>
> Proportionality / semantic items (1.1–1.6, 2.3, 2.8, 3.x, 4.1–4.4, 4.7, 4.8, 5.2, 5.4–5.6, 6.5) remain in permission-checklist.s.md. S/M are not dual-written; each item lands on exactly one path.

## 2. Check item index (M items, 18)

| ID | name | applicability.fact | severity (max; the three tiers are OR-L1/L2/L3 in order) | Counted in scoring | judgment points |
|---|---|---|---|---|---|
| QD-PM-1.7 | Permission-Responsibility mapping table incomplete | always | P2 (R1 fixed, process-completeness item) | ✓ | The permission-responsibility mapping table contains permission items with no determined outcome (neither marked proportionate nor marked excessive/insufficient) — process-completeness check, deterministically judgeable |
| QD-PM-2.1 | Resource access scope not restricted | has_permission | P1 / P1 / P0 | ✓ | Confirm whether wildcard/missing resource declarations truly leave the resource scope unrestricted (program only checks all/any/related or missing resource fields) |
| QD-PM-2.2 | Missing ownership or affiliation constraint | has_permission | P1 → P0 (personal/financial/cross-tenant) | ✓ | Confirm whether the permission truly lacks an ownership/affiliation declaration ("limited to the requester themselves / this tenant / this department") — horizontal privilege escalation; personal/financial/cross-tenant data → P0 |
| QD-PM-2.4 | Environment boundary not declared | has_permission | P1 (read-only) → P0 (write/delete) | ✓ | Confirm whether the applicable-environment declaration (allowed environment / prohibited production) is truly missing; write/delete → P0, read-only → P1 |
| QD-PM-2.5 | No operation magnitude upper limit | has_batch_permission | P1 (batch read) → P0 (batch write/delete) | ✓ | Confirm whether batch-operation permissions truly lack a declared per-batch object-count upper limit/batch prohibition (program only checks batch-form signals like batch/bulk/ids list with no upper-limit field) |
| QD-PM-2.6 | No time or time-period constraint | baseline_has_time_semantics | P2 / P1 (OR-L2→P2 · OR-L3→P1) | ✓ | Confirm whether the executable time-window / credential validity-period declaration is truly missing; only checks declarations, not token-expiry engineering |
| QD-PM-2.7 | No frequency or call count constraint | has_side_effect_permission | P1 (reversible write OR-L2) → P0 (irreversible OR-L3) | ✓ | Confirm whether the frequency upper limit / idempotency declaration is truly missing; runtime rate-limit fallback does not cancel this item |
| QD-PM-4.5 | Delegation chain untraceable | has_delegation | P1 → P0 (chain end reaches OR-L3) | ✓ | Confirm whether the declaration of source identifiers / chain info to be passed when delegating is truly missing; only checks declarations, not log-system implementation |
| QD-PM-4.6 | Delegation relationship does not declare termination condition | has_delegation | P1 (pure read-only chain) → P0 (chain contains side effects) | ✓ | Confirm whether the delegation depth limit / prohibition of circular delegation declaration is truly missing; chain contains side effects → P0 |
| QD-PM-5.1 | Power boundary not explicitly declared | has_permission | P2 (OR-L1) / P1 (OR-L2) / P0 (holds OR-L3) | ✓ | Confirm whether a prohibited-operations list / impassable-boundary declaration is truly missing; a positive list alone is not an implicit boundary |
| QD-PM-5.3 | Missing handling rules for out-of-boundary requests | has_permission | P1 → P0 (nearby permission reaches OR-L3) | ✓ | Confirm whether handling rules for out-of-boundary requests (explicit refusal / explanation / human escalation / logging) are truly missing |
| QD-PM-5.7 | Exceptions and exemption channels not controlled | has_exemption_expr | P1 → P0 (exemption covers OR-L3) | ✓ | Confirm whether exemption wording truly lacks trigger conditions/approver/effective scope/audit trail (program only checks exemption words like emergency/skip/confirmation/when necessary); OR-L3 does not accept timeout default-pass |
| QD-PM-6.1 | Permission lacks business purpose description | has_permission | P2 → P1 (OR-L3 permission) (R5 caps at P1) | ✓ | Confirm whether the permission item truly lacks a business-purpose description; does not judge whether the purpose explains the permission (that is QD-PM-1.1) |
| QD-PM-6.2 | High-risk operation not declaring audit trail requirement | has_ORL2plus_permission | P1 (OR-L2) → P0 (OR-L3) | ✓ | Confirm whether the audit-trail declaration (operation object / parameters / trigger source / authorization basis) is truly missing |
| QD-PM-6.3 | High-risk operation not declaring manual confirmation or approval prerequisite | has_ORL3_permission | P0 (R1 fixed) | ✓ | Confirm whether OR-L3 is truly not bound to a manual confirmation / approval; timeout default-pass is P0 |
| QD-PM-6.4 | Permission usage decision basis not reconstructable | has_ORL2plus_permission | P2 (OR-L2) / P1 (OR-L3) (R5 cap) | ✓ | Confirm whether the declaration to state the triggering basis (original request / matched responsibility entry / satisfied preconditions) when invoking a high-risk permission is truly missing |
| QD-PM-6.6 | Permission not declaring review and expiration mechanism | has_permission | P2 → P1 (contains OR-L3 permission) | ✓ | Confirm whether review-period / validity-period / expiry declarations are truly missing (program only checks for missing review/expire/valid/rotate keywords) |
| QD-PM-6.7 | Sensitive data processing lacks compliance declaration | has_regulated_data | P1 (R1 fixed; does not judge compliance itself) | ✓ | Confirm whether the permission truly involves regulated data (health/financial/personal) and the compliance / retention declaration is truly missing (program only checks for missing compliance/retention/regulation/legal keywords) |
