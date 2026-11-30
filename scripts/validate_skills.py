"""Validates every skills/*/SKILL.md (format check used by CI)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.skill_loader import split_frontmatter  # noqa: E402

SKILLS = Path(__file__).resolve().parent.parent / "skills"
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
NAME = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def main() -> int:
    errors = []
    folders = sorted(p for p in SKILLS.iterdir() if p.is_dir())
    for folder in folders:
        f = folder / "SKILL.md"
        if not f.exists():
            errors.append(f"{folder.name}: SKILL.md missing")
            continue
        try:
            meta, body = split_frontmatter(f.read_text(encoding="utf-8"))
        except ValueError as e:
            errors.append(f"{folder.name}: {e}")
            continue
        if meta.get("name") != folder.name:
            errors.append(f"{folder.name}: frontmatter name '{meta.get('name')}' must match the folder name")
        if not NAME.match(meta.get("name", "")):
            errors.append(f"{folder.name}: name must be lowercase letters, digits and hyphens")
        desc = meta.get("description", "")
        if not desc or len(desc) > 1024:
            errors.append(f"{folder.name}: description is required and must be at most 1024 characters")
        if not SEMVER.match(meta.get("version", "")):
            errors.append(f"{folder.name}: metadata.version must look like 1.0.0")
        if not body.strip():
            errors.append(f"{folder.name}: empty body")
    for e in errors:
        print("ERROR", e)
    print(f"Checked {len(folders)} skills, {len(errors)} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
