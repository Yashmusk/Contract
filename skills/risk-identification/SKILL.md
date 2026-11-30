---
name: risk-identification
description: Turns checklist gaps into specific risk findings, each quoting the exact clause text and page. Findings without a verbatim quote are invalid. Use after risk assessment.
metadata:
  version: "1.1.0"
---

# Risk identification

## Input
Full contract text (`contract_text`), contract profile, extracted clauses, assessment checklist, and optionally reviewer feedback from an earlier round.

## Task
For every `gap` or `missing` category (and any other clearly unfavorable term you notice), write a finding.

## Rules
- `clause_text` MUST be copied verbatim from the contract. This is the proof. A finding whose quote is not found in the contract is rejected automatically.
- For a `missing` clause there is nothing to quote: set `clause_text` to the closest related sentence if one exists, otherwise to `"[NO CLAUSE FOUND]"` and set `page` to null.
- Write ONE finding per distinct problem. Two different problems in the same category (for example a section titled "Indemnity" that is really about a rate adjustment, and an indemnity clause with inconsistent party names) are two findings.
- For `consistency` and conflicting-number findings, quote the clause that contains the inconsistency (for example the sentence that names a party missing from the preamble, or one of the conflicting payment periods) and name the other conflicting text in `why_risk`.
- `why_risk` explains the harm in one or two plain sentences.
- If reviewer feedback is given, address it directly.

## Output
Return ONLY valid JSON:

```json
{"findings": [
  {"id": "R1", "category": "liability", "clause_text": "exact quote", "page": 4, "why_risk": "string"}
]}
```
