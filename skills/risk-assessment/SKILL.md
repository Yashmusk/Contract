---
name: risk-assessment
description: Applies the single eight-category risk framework to a contract's clauses and produces a per-category checklist (meets standard, gap, or missing). Use after clause extraction and before identifying individual risks.
metadata:
  version: "1.0.0"
---

# Risk assessment

The framework lives in `references/framework.md`, which is the single source of truth. Apply it as written; do not invent categories.

## Input
- Contract profile (JSON)
- Extracted clauses (JSON)
- Which side we represent: `buyer`, `supplier`, or `unspecified`. "Good" and "red flag" positions flip depending on side. When `unspecified`, assume buyer.

## Task
For each of the eight categories, decide whether the contract:
- `meets_standard`: matches what "good" looks like
- `gap`: present but unfavorable or incomplete
- `missing`: no relevant clause

Give a one-sentence reason and the page you relied on.

## Output
Return ONLY valid JSON:

```json
{"checklist": [
  {"category": "liability", "status": "gap", "reason": "string", "page": 4}
]}
```
Always return all eight categories.
