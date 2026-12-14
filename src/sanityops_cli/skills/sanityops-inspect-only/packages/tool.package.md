---
title: tool.package — Tool Schema semantic discovery guide
source: checklists/tool-checklist.s.md
owner: Sanity AI Labs
license: CC BY-SA 4.0
---

# tool.package — Tool Schema semantic discovery guide

> This guide only directs attention. It is not a checklist and does not close the scope. First understand the tool's objective and actual behavior as a whole, then find real, impactful problems; findings outside the directions below are allowed.
> A declaration that should exist but is missing is itself a finding — do not treat "not seen" as "no problem".
> Do not answer item by item, and do not assume rule IDs in advance.

1. Do name, description and actual behavior agree: does the name read as read-only while the tool actually writes or causes side effects? Are description elements missing or contradictory to schema constraints? Is sensitive-parameter handling stated?

2. Is the authorization surface narrowed: does it expose parameters that should be system-controlled (such as `tenantId`, `token`, `admin`) while allowing the caller to fill them freely?

3. Parameter semantics and relationships: do parameters need format, unit, precision or time zone? Are dependencies and mutual exclusions between parameters expressed? Is the `additionalProperties` policy appropriate?

4. Executable context and dangerous defaults: do parameters enter executable contexts such as SQL, shell or code? Are default values or ranges dangerous?

5. Does the change description state impact: does it explain the impact on callers, data and systems? Is it consistent with the actual semantic change?

> Out of scope: deterministic defects in fields, formats, enums or boundaries (M path), cross-tool data flow (Cross), whether authorization matches responsibility (Permission), explicit risk (Explicit), runtime behavior.
