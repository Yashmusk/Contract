"""Orchestrator: moves each contract through the agents and pauses for human review."""
from __future__ import annotations

import json
import time
from pathlib import Path

from agents.intake import IntakeAgent, check_inputs
from agents.mitigation import MitigationAgent
from agents.reporter import ReporterAgent, register_table
from agents.risk_analyst import RiskAnalystAgent
from core.runlog import RunLog

MAX_REVIEW_ROUNDS = 3


def human_review(register: dict) -> tuple[bool, str]:
    """Returns (approved, feedback). The agent advises; a human approves."""
    print("\n" + register_table(register) + "\n")
    while True:
        ans = input(f"Review {register['contract']}: [a]pprove or [c]hanges needed? ").strip().lower()
        if ans in ("a", "approve"):
            return True, ""
        if ans in ("c", "changes"):
            return False, input("What should change? ").strip()


class Orchestrator:
    def __init__(self) -> None:
        self.intake, self.risk = IntakeAgent(), RiskAnalystAgent()
        self.mitigation, self.reporter = MitigationAgent(), ReporterAgent()

    def run(self, files: list[Path], side: str = "unspecified", auto_approve: bool = False,
            out_root: Path = Path("outputs")) -> Path:
        check_inputs(files)
        outdir = out_root / time.strftime("run_%Y%m%d_%H%M%S")
        outdir.mkdir(parents=True, exist_ok=True)
        log = RunLog()
        approved: list[dict] = []

        for f in files:
            try:
                parsed = self.intake.run(f, log)
            except Exception as e:  # one bad file must not stop the set
                log.event("orchestrator", f"{f.name}: skipped ({e})")
                continue
            feedback = None
            for round_no in range(1, MAX_REVIEW_ROUNDS + 1):
                register = self.risk.run(parsed, side, log, feedback)
                register = self.mitigation.run(register, log)
                if auto_approve:
                    log.event("orchestrator", f"{f.name}: AUTO-APPROVED (testing mode, no human review)")
                    ok = True
                else:
                    ok, feedback = human_review(register)
                if ok:
                    register["review"] = {"approved": True, "rounds": round_no, "auto": auto_approve}
                    break
            else:
                log.event("orchestrator", f"{f.name}: not approved after {MAX_REVIEW_ROUNDS} rounds, excluded from deck")
                continue
            approved.append(register)
            stem = Path(f).stem
            (outdir / f"{stem}.risk_register.json").write_text(json.dumps(register, indent=2), encoding="utf-8")
            (outdir / f"{stem}.risk_register.md").write_text(register_table(register), encoding="utf-8")

        if approved:
            result = self.reporter.run(approved, outdir, log)
            (outdir / "portfolio_summary.json").write_text(json.dumps(result["portfolio"], indent=2), encoding="utf-8")
        else:
            log.event("orchestrator", "no approved registers, so no deck was produced")
        log.save(outdir / "run_log.json")
        print(f"\nDone. Outputs in {outdir}")
        return outdir
