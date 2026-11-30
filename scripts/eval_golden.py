"""Compares a generated risk register with the golden answers (coarse, by category).

  python scripts/eval_golden.py outputs/run_xxx/neotech_service_contract_2.risk_register.json

An expected risk counts as found when the register has at least as many
findings in that category as the golden file expects (indemnity is expected twice).
This is only a first check; read the findings yourself to judge quality.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

GOLDEN = Path(__file__).resolve().parent.parent / "tests" / "golden"


def main(register_path: str) -> int:
    reg = json.loads(Path(register_path).read_text(encoding="utf-8"))
    stem = Path(register_path).name.split(".risk_register")[0]
    golden = json.loads((GOLDEN / f"{stem}.json").read_text(encoding="utf-8"))

    expected = Counter(i["category"] for i in golden["items"] if i["expected_risk"])
    found = Counter(r["category"] for r in reg["risks"])

    hit = total = 0
    for cat, n in sorted(expected.items()):
        got = min(found.get(cat, 0), n)
        hit, total = hit + got, total + n
        print(f"{'OK  ' if got == n else 'MISS'} {cat:15} expected {n}, found {found.get(cat, 0)}")
    extra = {c: n for c, n in found.items() if c not in expected}
    if extra:
        print(f"Extra categories flagged (check if they are real or false alarms): {extra}")
    pct = 100 * hit / total if total else 0
    print(f"\nRecall: {hit}/{total} = {pct:.0f}%  (target: 80% or more)")
    return 0 if pct >= 80 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
