---
title: cross.package — Cross-artifact consistency semantic discovery guide
source: checklists/cross-checklist.s.md
owner: Sanity AI Labs
license: CC BY-SA 4.0
---

# cross.package — Cross-artifact consistency semantic discovery guide

> This guide only directs attention. It is not a checklist and does not close the scope. First understand the real invocation, input/output and responsibility relationships among these artifacts, then find real, impactful problems; findings outside the directions below are allowed.
> A declaration that should exist but is missing is itself a finding — do not treat "not seen" as "no problem".
> Hunt contradictory declarations as actively as missing ones: treat every declarative surface (body, example, flow-chart branch, state-table row, tool-call example, schema, side-effect declaration) as a truth claim, and compare them pairwise. When two artifacts — or two surfaces of one artifact — state different facts about the same entity, parameter, event, unit, or state transition, that is a finding even when each declaration alone looks fine. The directions below are seed patterns, not a closed list.
> Do not answer item by item, and do not assume rule IDs in advance.

1. Do Prompt and Skill agree: do authorization, triggers, resources, permission boundaries, failure handling, output constraints and preconditions interlock?

2. Do Prompt and Tool agree: are invocation specification, parameter constraints, permission and risk boundaries, key error coverage, frequency expectations, and parameter semantics and units aligned? Compare the same entity, parameter, event, unit, or state transition across both surfaces for contradictory claims, not just missing alignment.

3. Do Skill and Tool agree: are input constraints, required-parameter sources, output structure, permissions and side effects, key error coverage, and frequency aligned? Compare the same entity, parameter, event, unit, or state transition across both surfaces for contradictory claims, not just missing alignment.

4. Is there circular invocation: across artifacts, multiple agents or skills, is there a closed loop or a relay that cannot terminate?

5. Do artifacts at the same layer conflict: do multiple Skill triggers overlap? Among multiple Tools, do sensitive data flow, semantic competition and type bridging hold? Where two artifacts describe the same entity, enum set, unit, or state transition, do they state the same fact?

> Out of scope: defects inside a single artifact (inside Prompt/Skill/Tool), existence and unique names (M path), whether authorization matches responsibility (Permission), explicit risk (Explicit), runtime behavior.
