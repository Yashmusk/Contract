"""Risk analyst agent: assesses, identifies and scores risks.
Skills: risk-assessment, risk-identification, risk-scoring."""
from __future__ import annotations

import json

from agents.base import run_skill
from core.quotes import NO_CLAUSE, quote_in_contract
from core.runlog import RunLog


def rating_for(score: int) -> str:
    return "High" if score >= 15 else "Medium" if score >= 8 else "Low"


def _clamp(v, lo=1, hi=5) -> int:
    try:
        return max(lo, min(hi, int(v)))
    except (TypeError, ValueError):
        return lo


class RiskAnalystAgent:
    @staticmethod
    def _split(findings: list[dict], text: str) -> tuple[list[dict], list[dict]]:
        kept, rejected = [], []
        for f in findings:
            quote = f.get("clause_text")
            if quote == NO_CLAUSE:
                f["quote_verified"] = None  # a missing clause has nothing to quote
                kept.append(f)
            elif quote_in_contract(quote, text):
                f["quote_verified"] = True
                kept.append(f)
            else:
                rejected.append({"id": f.get("id", "?"), "category": f.get("category"), "clause_text": quote})
        return kept, rejected

    def run(self, parsed: dict, side: str, log: RunLog, feedback: str | None = None) -> dict:
        name = parsed["contract"]
        base = {"contract_profile": parsed["profile"], "clauses": parsed["clauses"], "our_side": side,
                "contract_text": parsed["text"]}  # full text: needed to spot conflicts between sections

        log.event("risk_analyst", f"{name}: assessing against framework")
        checklist = run_skill("risk-assessment", base, log).get("checklist", [])

        log.event("risk_analyst", f"{name}: identifying risks")
        ident_payload = {**base, "checklist": checklist}
        if feedback:
            ident_payload["reviewer_feedback"] = feedback
        findings = run_skill("risk-identification", ident_payload, log).get("findings", [])

        # Guardrail: a finding must quote the contract, or it is rejected.
        kept, rejected = self._split(findings, parsed["text"])
        if rejected:
            log.event("risk_analyst", f"{name}: {len(rejected)} findings failed the quote check; asking for exact quotes")
            note = ("QUOTE CHECK FAILED. These findings quoted text that is not in contract_text word for word: "
                    + json.dumps([{"id": r["id"], "category": r["category"], "quote": r["clause_text"]} for r in rejected])
                    + ". Re-issue ONLY these findings with the same ids, copying the quote exactly from "
                      "contract_text. Leave a finding out if no such text exists.")
            retry = {**ident_payload, "reviewer_feedback": ((feedback + "\n") if feedback else "") + note}
            again = run_skill("risk-identification", retry, log).get("findings", [])
            ids = {r["id"] for r in rejected}
            fixed, _ = self._split([f for f in again if f.get("id") in ids], parsed["text"])
            kept += fixed
            fixed_ids = {f["id"] for f in fixed}
            rejected = [r for r in rejected if r["id"] not in fixed_ids]
        if rejected:
            log.event("risk_analyst", f"{name}: rejected (no verbatim quote): "
                      + "; ".join(f"{r['id']} {r['category']}: {str(r['clause_text'])[:80]!r}" for r in rejected))

        log.event("risk_analyst", f"{name}: scoring {len(kept)} risks")
        scored = run_skill("risk-scoring", {"findings": kept}, log).get("scored", [])
        by_id = {s.get("id"): s for s in scored}
        risks = []
        for f in kept:
            s = by_id.get(f.get("id"), {})
            lik, imp = _clamp(s.get("likelihood")), _clamp(s.get("impact"))
            score = lik * imp  # recomputed here, never trusted from the model
            risks.append({**f, "likelihood": lik, "impact": imp, "score": score,
                          "rating": rating_for(score), "rationale": s.get("rationale", "")})
        risks.sort(key=lambda r: r["score"], reverse=True)
        return {"contract": name, "profile": parsed["profile"], "checklist": checklist,
                "risks": risks, "rejected_findings": rejected}
