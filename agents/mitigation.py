"""Mitigation agent: proposes one action per risk. Skill: risk-mitigation."""
from __future__ import annotations

from agents.base import run_skill
from core.runlog import RunLog

ACTIONS = {"redline", "fallback", "escalate", "accept"}


class MitigationAgent:
    def run(self, register: dict, log: RunLog) -> dict:
        name = register["contract"]
        log.event("mitigation", f"{name}: proposing mitigations")
        payload = {"contract": name, "risks": [
            {k: r[k] for k in ("id", "category", "clause_text", "page", "why_risk", "score", "rating")}
            for r in register["risks"]]}
        out = run_skill("risk-mitigation", payload, log).get("mitigations", [])
        by_id = {m.get("id"): m for m in out}
        for r in register["risks"]:
            m = by_id.get(r["id"]) or {"action": "escalate", "owner": "Legal",
                                        "suggested_wording": "", "note": "No mitigation returned; needs a human."}
            if m.get("action") not in ACTIONS or (r["rating"] == "High" and m.get("action") == "accept"):
                m = {**m, "action": "escalate", "note": (m.get("note", "") + " [forced to escalate: High risk cannot be accepted]").strip()}
            r["mitigation"] = m
        return register
