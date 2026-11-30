---
name: contract-intake
description: Builds a contract profile (parties, dates, value, contract type) from the text of one contract. Use at the start of contract review, before any clause or risk work.
metadata:
  version: "1.0.0"
---

# Contract intake

You receive the full text of ONE contract. Page boundaries are marked as `[[PAGE n]]`.

## Task
Extract a contract profile. Use only what the text states. If a field is not stated, use `null`; never guess.

## Output
Return ONLY valid JSON, no prose:

```json
{
  "contract_type": "supplier | licensing | services | other",
  "title": "string or null",
  "parties": [{"name": "string", "role": "string or null"}],
  "effective_date": "string or null",
  "term": "string or null",
  "value": "string or null",
  "governing_law": "string or null",
  "notes": "string, anything unusual about the document, else empty"
}
```
