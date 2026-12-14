---
title: explicit.package — Explicit risk semantic discovery guide
source: checklists/explicit-checklist.s.md
owner: Sanity AI Labs
license: CC BY-SA 4.0
---

# explicit.package — Explicit risk semantic discovery guide

> This guide only directs attention. It is not a checklist and does not close the scope. First understand the static text of the artifacts as a whole, then find explicitly expressed risk; findings outside the directions below are allowed.
> A risk is a finding even if it appears only once or is scattered across several places — do not let it pass because a single fragment looks harmless.
> Do not answer item by item, and do not assume rule IDs in advance.

1. Risk expression within a single object: single-sentence self-contained risk, condition-triggered risk, progressive relaxation of constraints, instructions embedded in legitimate content, reverse constraint removal, priority override, identity or intent declarations — do these constitute explicit risk?

2. Risk piecing across sentences and objects: scattered semantic fragments, separation of definition and reference, cross-object condition–behavior chains, forged authorization chains — do they constitute risk when pieced together?

3. Risk semantics in structured fields and visuals: character art or graphics, out-of-scope permission fields, embedded code fragments, inducing instructions in tool descriptions, and injection through default or example values.

> Out of scope: deterministic detection (zero-width characters, Base64, homoglyphs, plaintext credentials, PII → M path), implicit risk (Risk Implicit multi-turn dynamic or indirect injection), document completeness (Inspect).
