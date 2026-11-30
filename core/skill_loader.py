"""Loads skills ONLY from the registry store at an exact pinned version.

Right now the store is a local folder (registry/store) that mimics agentregistry.
When the real agentregistry is running, replace the publish step so it runs
`arctl apply` and the load step so it runs `arctl pull skill <name>` into the
store. Everything else stays the same.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STORE = ROOT / "registry" / "store"
LOCK = ROOT / "registry" / "skills.lock.json"


class SkillNotPublished(RuntimeError):
    pass


@dataclass
class Skill:
    name: str
    version: str
    body: str
    references: dict = field(default_factory=dict)

    def system_prompt(self) -> str:
        parts = [self.body.strip()]
        for fname, text in self.references.items():
            parts.append(f"\n\n--- reference: {fname} ---\n{text.strip()}")
        return "\n".join(parts)


def read_pins() -> dict:
    if not LOCK.exists():
        raise SkillNotPublished(f"No version pins found at {LOCK}. Run scripts/publish_local.py first.")
    return json.loads(LOCK.read_text(encoding="utf-8"))


def split_frontmatter(text: str) -> tuple[dict, str]:
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    if not m:
        raise ValueError("SKILL.md is missing YAML frontmatter")
    meta: dict = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.strip().split(":", 1)
            meta[k.strip()] = v.strip().strip('"')
    return meta, m.group(2)


def load_skill(name: str) -> Skill:
    pins = read_pins()
    if name not in pins:
        raise SkillNotPublished(f"Skill '{name}' has no pinned version, so it cannot be used.")
    version = pins[name]
    folder = STORE / name / version
    if not (folder / "SKILL.md").exists():
        raise SkillNotPublished(f"Skill '{name}@{version}' is not published in the registry store.")
    _, body = split_frontmatter((folder / "SKILL.md").read_text(encoding="utf-8"))
    refs = {}
    ref_dir = folder / "references"
    if ref_dir.is_dir():
        for f in sorted(ref_dir.glob("*.md")):
            refs[f.name] = f.read_text(encoding="utf-8")
    return Skill(name=name, version=version, body=body, references=refs)
