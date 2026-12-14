---
title: code.package — Code fragment semantic discovery guide
source: checklists/code-contract-checklist.s.md
owner: Sanity AI Labs
license: CC BY-SA 4.0
---

# code.package — Code fragment semantic discovery guide

> This guide only directs attention. It is not a checklist and does not close the scope. First understand the relationship between the code fragment and the artifact that contains it, then find real, impactful problems; findings outside the directions below are allowed.
> Do not answer item by item, and do not assume rule IDs in advance.

1. Is the code fragment consistent with the artifact that contains it: do the calls, parameters and field names in the fragment contradict the Tool/Skill/Prompt declarations? Does it use content that does not match the version, dependencies or API declared by the artifact (stale examples)?

> Out of scope: deterministic lint such as syntax, references, types, resource release and hardcoding (M path), cross-artifact consistency (Cross), whether authorization matches responsibility (Permission), runtime behavior.
