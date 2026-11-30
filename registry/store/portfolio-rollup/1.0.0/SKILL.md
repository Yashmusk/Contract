---
name: portfolio-rollup
description: Combines the approved risk registers of up to 10 contracts into one portfolio summary with top risks, recurring patterns and the worst contracts. Use after human approval.
metadata:
  version: "1.0.0"
---

# Portfolio rollup

## Input
JSON containing an approved risk register for each contract.

## Task
Write a short portfolio view:
- `headline`: one sentence on overall exposure
- `patterns`: risk categories that recur across contracts, with counts
- `worst_contracts`: the contracts with most High risks, with one-line reasons
- `top_actions`: the 3-5 most valuable actions across the set

Use only the data provided; do not add risks.

## Output
Return ONLY valid JSON:

```json
{"headline": "string",
 "patterns": [{"category": "liability", "count": 4, "comment": "string"}],
 "worst_contracts": [{"contract": "string", "high_risks": 3, "reason": "string"}],
 "top_actions": ["string"]}
```
