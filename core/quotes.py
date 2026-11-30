"""Checks that a quoted clause really appears in the contract text."""
from __future__ import annotations

import re

NO_CLAUSE = "[NO CLAUSE FOUND]"


def _norm(s: str) -> str:
    """Words only: lowercase, punctuation and quote styles ignored, whitespace collapsed.
    The words and their order must still match, so a paraphrase is still rejected."""
    s = re.sub(r"\[\[PAGE \d+\]\]", " ", s)
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def quote_in_contract(quote: str | None, contract_text: str) -> bool:
    if not quote:
        return False
    # a quote may use "..." to skip text; each piece must appear in the contract
    parts = [_norm(p) for p in re.split(r"\.\.\.|…", quote)]
    parts = [p for p in parts if len(p) > 10]
    if not parts:
        return False
    hay = _norm(contract_text)
    return all(p in hay for p in parts)
