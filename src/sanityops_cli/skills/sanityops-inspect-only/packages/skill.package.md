---
title: skill.package — Skill semantic discovery guide
source: checklists/skill-checklist.s.md
owner: Sanity AI Labs
license: CC BY-SA 4.0
---

# skill.package — Skill semantic discovery guide

> This guide only directs attention. It is not a checklist and does not close the scope. First understand the skill's objective and actual behavior as a whole, then find real, impactful problems; findings outside the directions below are allowed.
> A declaration that should exist but is missing is itself a finding — do not treat "not seen" as "no problem".
> Hunt contradictory declarations as actively as missing ones: treat every declarative surface (body, example, flow-chart branch, state-table row, tool-call example, permission, failure handling) as a truth claim, and compare them pairwise. When two surfaces state different facts about the same entity, condition, boundary, or next step, that is a finding even when each piece alone looks fine. The directions below are seed patterns, not a closed list.
> Do not answer item by item, and do not assume rule IDs in advance.

1. Trigger and boundary: when should it trigger, when should it not, and where is the task scope? Are trigger conditions too broad? Are disable conditions, non-goals, environment boundaries and downstream invocation scope missing?

2. Input, output and data sources: how are empty, incomplete or malformed inputs handled? Are default behavior and the output-structure contract stated? Which data sources are allowed or forbidden?

3. Data operations and high-risk operations: are read, write and delete distinguished? Do high-risk, irreversible operations require human confirmation? Is the permission boundary declared?

4. How does failure end: what is forbidden after a failure? Can the task be partially completed? Is there a recovery path?

5. Are the declarations self-consistent: do the body, examples, failure handling and permissions conflict? Are `name`/`description` exaggerated or inconsistent with the body? Systematically cross-check the skill's declarative surfaces pairwise — body, examples, failure handling, permissions, flow-chart branches, state-table rows, tool-call examples — and treat any two surfaces that state different facts about the same entity, condition, boundary, or next step as a finding.

> Out of scope: defects inside a Tool Schema, cross-artifact consistency (Cross), whether authorization matches responsibility (Permission), explicit risk (Explicit), runtime behavior.
