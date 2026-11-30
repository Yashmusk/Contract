---
name: risk-scoring
description: Scores each risk finding on likelihood (1-5) and impact (1-5) and assigns a High, Medium or Low rating. Use after risk identification.
metadata:
  version: "1.0.0"
---

# Risk scoring

## Task
For each finding, set:
- `likelihood` 1-5: how likely the harm is to occur in practice
- `impact` 1-5: how severe the harm is if it occurs
- `score` = likelihood x impact (the code recomputes and checks this)
- `rating`: High (15-25), Medium (8-14), Low (1-7)

Add a one-sentence `rationale`. Be consistent: the same kind of gap should score the same way across contracts.

## Output
Return ONLY valid JSON, one entry per finding id:

```json
{"scored": [
  {"id": "R1", "likelihood": 4, "impact": 5, "score": 20, "rating": "High", "rationale": "string"}
]}
```
