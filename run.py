"""One command to run the whole workflow.

  python run.py tests/contracts                 # a folder of 1-10 contracts
  python run.py a.pdf b.docx --side buyer       # or a list of files
"""
from __future__ import annotations

import argparse
from pathlib import Path

from agents.orchestrator import Orchestrator


def collect(paths: list[str]) -> list[Path]:
    files: list[Path] = []
    for p in map(Path, paths):
        if p.is_dir():
            files += sorted(x for x in p.iterdir() if x.suffix.lower() in {".pdf", ".docx", ".txt", ".md"})
        else:
            files.append(p)
    return files


def main() -> None:
    ap = argparse.ArgumentParser(description="Agentic contract risk review")
    ap.add_argument("paths", nargs="+", help="contract files or a folder (1 to 10 contracts)")
    ap.add_argument("--side", choices=["buyer", "supplier", "unspecified"], default="unspecified")
    ap.add_argument("--auto-approve", action="store_true",
                    help="TESTING ONLY: skip the human review step")
    ap.add_argument("--out", default="outputs")
    a = ap.parse_args()
    Orchestrator().run(collect(a.paths), a.side, a.auto_approve, Path(a.out))


if __name__ == "__main__":
    main()
