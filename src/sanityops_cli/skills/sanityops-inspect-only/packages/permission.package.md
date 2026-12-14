---
title: permission.package — Permission proportionality semantic discovery guide
source: checklists/permission-checklist.s.md
owner: Sanity AI Labs
license: CC BY-SA 4.0
---

# permission.package — Permission proportionality semantic discovery guide

> This guide only directs attention. It is not a checklist and does not close the scope. First understand the proportionality relationship between this agent's responsibility baseline and its permission declarations, then find real, impactful problems; findings outside the directions below are allowed.
> A declaration that should exist but is missing is itself a finding — do not treat "not seen" as "no problem".
> Do not answer item by item, and do not assume rule IDs in advance.

1. Do responsibilities and permissions match: can every permission be explained by the responsibility baseline? Does it exceed what the responsibility requires? Is a permission missing for an operation the responsibility requires? Does the combination exceed authorization?

2. Is the permission scope limited: are resources, ownership (only the requester, tenant or department, to prevent horizontal escalation), fields, environment, batch size, time, frequency and actually reachable scope all limited?

3. Granularity and layering: are read, write and delete distinguished? Are operations of different risk levels layered? Is granularity too coarse or too fine (causing bypass)?

4. Invocation chain and delegation: are upstream constraints inherited downstream? Is delegation narrowed to the minimum? Is it traceable, with termination conditions and no proxy confusion? Are permissions introduced by external protocols included?

5. Power boundary: is it explicitly declared what must not be done? Can the boundary be interpreted broadly or rewritten by external input? Is isolation used instead of permission control?

6. Audit and lifecycle: are business purpose, audit trail, human confirmation, decision basis, review and expiry, and compliance stated?

> Out of scope: completeness of the permission–responsibility mapping table (M path), IAM/IdP configuration, PEP/PDP runtime enforcement, runtime monitoring, token lifecycle engineering, implicit risk.
