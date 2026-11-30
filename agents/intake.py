"""Intake agent: turns a contract file into a profile and labeled clauses.
Skills: contract-intake, clause-extraction."""
from __future__ import annotations

from pathlib import Path

from agents.base import run_skill
from core.docs import read_contract
from core.quotes import quote_in_contract
from core.runlog import RunLog

MAX_CONTRACTS = 10
ALLOWED = {".pdf", ".docx", ".txt", ".md"}


def check_inputs(files: list[Path]) -> None:
    if not 1 <= len(files) <= MAX_CONTRACTS:
        raise ValueError(f"Provide 1 to {MAX_CONTRACTS} contracts, got {len(files)}")
    for f in files:
        if f.suffix.lower() not in ALLOWED:
            raise ValueError(f"Unsupported file type: {f.name} (use PDF or Word)")


class IntakeAgent:
    def run(self, path: Path, log: RunLog) -> dict:
        text = read_contract(path)
        log.event("intake", f"{path.name}: building profile")
        profile = run_skill("contract-intake", text, log)
        log.event("intake", f"{path.name}: extracting clauses")
        clauses = run_skill("clause-extraction", text, log).get("clauses", [])
        for c in clauses:
            if c.get("present") and c.get("text"):
                c["quote_verified"] = quote_in_contract(c["text"], text)
        bad = [c["label"] for c in clauses if c.get("present") and c.get("quote_verified") is False]
        if bad:
            log.event("intake", f"{path.name}: clause quotes not found verbatim for {bad}")
        return {"contract": path.name, "text": text, "profile": profile, "clauses": clauses}
