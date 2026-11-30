---
name: clause-extraction
description: Finds and labels the key clauses of a contract (liability, indemnity, termination, payment, IP, data privacy, renewal, governing law) with exact text and page numbers. Use after contract intake.
metadata:
  version: "1.0.0"
---

# Clause extraction

You receive the full text of ONE contract with page markers `[[PAGE n]]`.

## Task
Find every clause that belongs to one of these labels:
`liability`, `indemnity`, `termination`, `payment`, `ip`, `data_privacy`, `renewal`, `governing_law`.

## Rules
- `text` must be copied EXACTLY from the contract (same words, same order). Do not paraphrase or fix typos.
- Keep each quote to the operative sentence(s), up to about 120 words.
- `page` is the number from the nearest preceding `[[PAGE n]]` marker.
- If a label has no clause, still list it with `"present": false`, `"text": null`, `"page": null`. A missing clause is itself important.

## Output
Return ONLY valid JSON:

```json
{"clauses": [
  {"label": "liability", "present": true, "heading": "string or null", "text": "exact quote", "page": 3}
]}
```
