# Contract risk agent

Agentic workflow that reviews 1 to 10 contracts and produces a risk register per contract, a portfolio summary and a short executive deck. Everything runs from versioned skills; a human approves the risk register before the deck is built. Output is advice, not legal advice.

## Flow
```
contracts -> Intake -> Risk analyst -> Mitigation -> HUMAN REVIEW -> Reporter -> outputs
                            ^---------- changes needed ----------|
```
| Agent | Skills |
|---|---|
| Orchestrator | none, calls the others |
| Intake | contract-intake, clause-extraction |
| Risk analyst | risk-assessment, risk-identification, risk-scoring |
| Mitigation | risk-mitigation |
| Reporter | portfolio-rollup, presentation |

## Setup
```
pip install -r requirements.txt
cp .env.example .env        # add your ANTHROPIC_API_KEY (never commit .env)
python scripts/publish_local.py    # publish + pin skills (local registry stand-in)
```

## Run (one command)
```
python run.py tests/contracts --side buyer
python run.py contract.pdf --side supplier
```
Results land in `outputs/run_<time>/`: `*.risk_register.json|md`, `portfolio_summary.json`, `executive_deck.pptx`, `run_log.json` (lists the exact skill versions used).

`--auto-approve` skips the human review and is for testing only.

## Guardrails built into the code
- A skill loads only if it is published in the registry store and pinned in `registry/skills.lock.json`.
- A risk finding whose quote is not found verbatim in the contract is rejected (`core/quotes.py`). Missing clauses are marked `[NO CLAUSE FOUND]`.
- Scores are recomputed in code (likelihood x impact); High risks can never be "accept".
- Max 10 contracts; PDF or Word only; scanned images are out of scope.

## Status / decisions
- **Registry:** `registry/store` is a LOCAL STAND-IN for agentregistry (needs a Kubernetes cluster, see the case study). Replace publish with `arctl apply` and loading with `arctl pull skill` once it runs. Document the reason here.
- **Skill scanner:** the Cisco Skill Scanner step in `.github/workflows/skills-ci.yml` is still a TODO.
- **Icertis template:** put the brand template at `templates/icertis.pptx`; until then the deck uses a plain default layout. Ask the mentor for the ready-made Icertis presentation skill (the case study's default for the deck).
- **Tests:** `python -m pytest tests` runs offline with a stub LLM. Real accuracy against golden answers is still to do (`tests/golden/`).
