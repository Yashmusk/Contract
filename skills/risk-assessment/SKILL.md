---
name: risk-assessment
description: Applies the single nine-category risk framework to a contract's clauses and produces a per-category checklist (meets standard, gap, or missing). Use after clause extraction and before identifying individual risks.
metadata:
  version: "1.1.0"
---

# Risk assessment

The framework lives in `references/framework.md`, which is the single source of truth. Apply it as written; do not invent categories.

## Input
- Full contract text (`contract_text`, with `[[PAGE n]]` markers)
- Contract profile (JSON)
- Extracted clauses (JSON)
- Which side we represent: `buyer`, `supplier`, or `unspecified`. "Good" and "red flag" positions flip depending on side. When `unspecified`, assume buyer.

## Task
Read the WHOLE contract, not only the extracted clauses, because some problems are only visible by comparing sections: conflicting numbers (for example three different payment periods), a section whose heading does not match its content, party names that differ from the preamble, or locations that contradict the preamble. Judge clauses by what they say, not by their headings.

For each of the nine categories, decide whether the contract:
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
Always return all nine categories (the last one is `consistency`).
