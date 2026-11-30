---
name: risk-mitigation
description: Recommends one action per risk (redline, fallback, escalate or accept) with an owner role and suggested wording, using the fallback playbook. Use after risk scoring.
metadata:
  version: "1.0.0"
---

# Risk mitigation

Use `references/fallback-playbook.md` for acceptable middle positions.

## Task
For each scored risk choose exactly one action:
- `redline`: proposed replacement clause
- `fallback`: an acceptable middle position from the playbook
- `escalate`: send to legal or finance
- `accept`: with a stated reason (normally only Low risks)

High risks must be `redline`, `fallback` or `escalate`, never `accept`.

## Output
Return ONLY valid JSON:

```json
{"mitigations": [
  {"id": "R1", "action": "redline", "owner": "Legal", "suggested_wording": "string", "note": "string"}
]}
```
This is advice for a human reviewer, not legal advice.
