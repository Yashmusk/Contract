"""Checks that a quoted clause really appears in the contract text."""
from __future__ import annotations

import re

NO_CLAUSE = "[NO CLAUSE FOUND]"


def _norm(s: str) -> str:
    s = re.sub(r"\[\[PAGE \d+\]\]", " ", s)
    s = s.replace("’", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", s).strip().lower()


def quote_in_contract(quote: str | None, contract_text: str) -> bool:
    if not quote:
        return False
    q = _norm(quote).strip(" .\"'")
    parts = [p.strip(" .\"'") for p in re.split(r"\.\.\.|…", q) if len(p.strip()) > 10]
    if not parts:
        return False
    hay = _norm(contract_text)
    return all(p in hay for p in parts)
