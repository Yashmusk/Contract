"""Thin LLM wrapper. Swap this file to change provider; nothing else depends on it."""
from __future__ import annotations

import json
import os
import re

MODEL = os.environ.get("CRA_MODEL", "claude-sonnet-5-5")


def complete(system: str, user: str, max_tokens: int = 8000) -> str:
    import anthropic  # imported lazily so tests can run without it

    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment
    msg = client.messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")


def parse_json(text: str) -> dict:
    text = text.strip()
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("No JSON object in model output")
    return json.loads(text[start : end + 1])


def complete_json(system: str, user: str, max_tokens: int = 8000) -> dict:
    out = complete(system, user, max_tokens)
    try:
        return parse_json(out)
    except (ValueError, json.JSONDecodeError):
        retry = complete(
            system,
            user + "\n\nYour last reply was not valid JSON. Return ONLY the JSON object.",
            max_tokens,
        )
        return parse_json(retry)
