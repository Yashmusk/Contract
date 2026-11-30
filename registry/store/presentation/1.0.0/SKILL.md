---
name: presentation
description: Produces the content of a 5 to 7 slide executive deck (title, portfolio overview, top risks, patterns, mitigation plan, decisions needed) for rendering in the Icertis brand template. Use after the portfolio rollup.
metadata:
  version: "1.0.0"
---

# Presentation

## Input
Portfolio summary plus the approved registers and mitigations.

## Task
Plan 5 to 7 slides. Each slide has a short title and 3-5 bullets of at most 15 words each. Audience is executive: plain language, numbers where possible.

Required slides: title, portfolio overview, top risks, patterns across contracts, mitigation plan, decisions needed. Add one more only if useful.

## Output
Return ONLY valid JSON:

```json
{"slides": [{"title": "string", "bullets": ["string"]}]}
```
Rendering into the Icertis template is done by `core/deck.py`, which uses `templates/icertis.pptx` when that file is present.
