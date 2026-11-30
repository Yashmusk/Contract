"""Offline smoke test: runs the whole workflow with a stub LLM (no API key needed)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core import llm  # noqa: E402
from core.quotes import quote_in_contract  # noqa: E402
from core.skill_loader import SkillNotPublished, load_skill  # noqa: E402

CONTRACT = (
    "SERVICES AGREEMENT between Acme Ltd and Beta Corp.\n"
    "Liability. The Supplier shall have unlimited liability for all losses arising under this Agreement.\n"
    "Renewal. This Agreement renews automatically each year and fees increase by 10 percent on renewal.\n"
)


def fake_complete_json(system, user, max_tokens=8000):
    s = system.lower()
    if "contract intake" in s:
        return {"contract_type": "services", "parties": [{"name": "Acme Ltd"}, {"name": "Beta Corp"}]}
    if "clause extraction" in s:
        return {"clauses": [{"label": "liability", "present": True, "page": 1,
                             "text": "The Supplier shall have unlimited liability for all losses arising under this Agreement."}]}
    if "risk assessment" in s:
        return {"checklist": [{"category": "liability", "status": "gap", "reason": "unlimited", "page": 1}]}
    if "risk identification" in s:
        return {"findings": [
            {"id": "R1", "category": "liability", "page": 1, "why_risk": "uncapped",
             "clause_text": "The Supplier shall have unlimited liability for all losses arising under this Agreement."},
            {"id": "R2", "category": "payment", "page": 1, "why_risk": "made up",
             "clause_text": "This sentence does not exist in the contract at all."}]}
    if "risk scoring" in s:
        return {"scored": [{"id": "R1", "likelihood": 4, "impact": 5, "score": 999, "rating": "Low", "rationale": "x"}]}
    if "risk mitigation" in s:
        return {"mitigations": [{"id": "R1", "action": "accept", "owner": "Legal", "suggested_wording": "", "note": ""}]}
    if "portfolio rollup" in s:
        return {"headline": "h", "patterns": [], "worst_contracts": [], "top_actions": ["a"]}
    if "presentation" in s:
        return {"slides": [{"title": "T", "bullets": ["b"]}, {"title": "S2", "bullets": ["x", "y"]}]}
    raise AssertionError("unexpected skill prompt")


def test_quote_check():
    assert quote_in_contract("unlimited   liability for all losses", CONTRACT)
    assert not quote_in_contract("capped liability", CONTRACT)


def test_unpublished_skill_is_refused(tmp_path, monkeypatch):
    import core.skill_loader as sl
    monkeypatch.setattr(sl, "LOCK", tmp_path / "none.json")
    try:
        load_skill("risk-scoring")
        assert False, "should have refused"
    except SkillNotPublished:
        pass


def test_end_to_end(tmp_path, monkeypatch):
    from agents.orchestrator import Orchestrator
    from scripts.publish_local import main as publish

    publish([])  # publish and pin all skills into the local store
    monkeypatch.setattr(llm, "complete_json", fake_complete_json)
    f = tmp_path / "c1.txt"
    f.write_text(CONTRACT, encoding="utf-8")
    out = Orchestrator().run([f], "buyer", auto_approve=True, out_root=tmp_path)

    reg = json.loads(next(out.glob("*.risk_register.json")).read_text())
    assert [r["id"] for r in reg["risks"]] == ["R1"]          # made-up quote was rejected
    assert [r["id"] for r in reg["rejected_findings"]] == ["R2"]
    assert reg["risks"][0]["score"] == 20                      # recomputed, not the model's 999
    assert reg["risks"][0]["rating"] == "High"
    assert reg["risks"][0]["mitigation"]["action"] == "escalate"  # High cannot be accepted
    assert (out / "executive_deck.pptx").exists()
    log = json.loads((out / "run_log.json").read_text())
    assert log["skills_used"]["risk-scoring"] == "1.0.0"       # versions are logged
