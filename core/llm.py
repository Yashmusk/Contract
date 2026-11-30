"""Thin LLM wrapper. Swap this file to change provider; nothing else depends on it.

Pick the provider with CRA_PROVIDER (default: groq if GROQ_API_KEY is set,
otherwise anthropic). Override the model with CRA_MODEL.
"""
from __future__ import annotations

import json
import os
from pathlib import Path


def _load_env() -> None:
    """Read KEY=VALUE lines from the project's .env (never committed). Real env vars win."""
    env = Path(__file__).resolve().parent.parent / ".env"
    if not env.exists():
        return
    for line in env.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        v = v.strip().strip('"').strip("'")
        if v:
            os.environ.setdefault(k.strip(), v)


_load_env()

PROVIDER = os.environ.get("CRA_PROVIDER") or ("groq" if os.environ.get("GROQ_API_KEY") else "anthropic")
DEFAULT_MODELS = {
    "groq": "llama-3.3-70b-versatile",  # check the Groq console for currently available models
    "anthropic": "claude-sonnet-5-5",
}
MODEL = os.environ.get("CRA_MODEL", DEFAULT_MODELS[PROVIDER])


def complete(system: str, user: str, max_tokens: int = 8000) -> str:
    if PROVIDER == "groq":
        from groq import Groq  # imported lazily so tests run without it

        client = Groq()  # reads GROQ_API_KEY from the environment
        resp = client.chat.completions.create(
            model=MODEL,
            max_tokens=max_tokens,
            temperature=0,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        )
        return resp.choices[0].message.content or ""

    import anthropic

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
