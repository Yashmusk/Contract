"""Reporter agent: portfolio rollup and executive deck.
Skills: portfolio-rollup, presentation."""
from __future__ import annotations

from pathlib import Path

from agents.base import run_skill
from core.deck import render_deck
from core.runlog import RunLog


def register_table(reg: dict) -> str:
    lines = [f"## {reg['contract']}", "",
             "| ID | Category | Rating | Score | Page | Quote | Action |", "|---|---|---|---|---|---|---|"]
    for r in reg["risks"]:
        q = (r.get("clause_text") or "").replace("|", "/").replace("\n", " ")
        q = q if len(q) <= 160 else q[:157] + "..."
        lines.append(f"| {r['id']} | {r['category']} | {r['rating']} | {r['score']} | {r.get('page') or '-'} "
                     f"| {q} | {r.get('mitigation', {}).get('action', '-')} |")
    return "\n".join(lines)


class ReporterAgent:
    def run(self, approved: list[dict], outdir: Path, log: RunLog) -> dict:
        slim = [{"contract": r["contract"], "risks": [
            {k: x.get(k) for k in ("id", "category", "rating", "score", "why_risk")} for x in r["risks"]]}
            for r in approved]
        log.event("reporter", "rolling up portfolio")
        rollup = run_skill("portfolio-rollup", {"registers": slim}, log)
        log.event("reporter", "planning deck")
        slides = run_skill("presentation", {"portfolio": rollup, "registers": slim}, log).get("slides", [])
        deck = render_deck(slides, outdir / "executive_deck.pptx")
        log.event("reporter", f"deck written: {deck.name} ({len(slides)} slides)")
        return {"portfolio": rollup, "slides": slides, "deck": str(deck)}
