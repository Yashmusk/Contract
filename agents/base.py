"""Shared helper: run one registry skill against a JSON payload."""
from __future__ import annotations

import json

from core import llm
from core.runlog import RunLog
from core.skill_loader import load_skill


def run_skill(skill_name: str, payload: dict | str, log: RunLog, max_tokens: int = 8000) -> dict:
    skill = load_skill(skill_name)  # raises if not published / not pinned
    log.skill(skill.name, skill.version)
    user = payload if isinstance(payload, str) else json.dumps(payload, indent=2)
    return llm.complete_json(skill.system_prompt(), user, max_tokens)
