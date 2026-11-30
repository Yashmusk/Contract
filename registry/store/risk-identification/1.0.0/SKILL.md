---
name: risk-identification
description: Turns checklist gaps into specific risk findings, each quoting the exact clause text and page. Findings without a verbatim quote are invalid. Use after risk assessment.
metadata:
  version: "1.0.0"
---

# Risk identification

## Input
Contract profile, extracted clauses, assessment checklist, and optionally reviewer feedback from an earlier round.

## Task
For every `gap` or `missing` category (and any other clearly unfavorable term you notice), write a finding.

## Rules
- `clause_text` MUST be copied verbatim from the contract. This is the proof. A finding whose quote is not found in the contract is rejected automatically.
- For a `missing` clause there is nothing to quote: set `clause_text` to the closest related sentence if one exists, otherwise to `"[NO CLAUSE FOUND]"` and set `page` to null.
- `why_risk` explains the harm in one or two plain sentences.
- If reviewer feedback is given, address it directly.

## Output
Return ONLY valid JSON:

```json
{"findings": [
  {"id": "R1", "category": "liability", "clause_text": "exact quote", "page": 4, "why_risk": "string"}
]}
```
