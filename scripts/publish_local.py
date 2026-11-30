"""LOCAL STAND-IN for publishing to agentregistry.

Copies skills/<name> into registry/store/<name>/<version>/ and pins the version
in registry/skills.lock.json. Skills must pass validation first.

Once real agentregistry is running, publish with `arctl apply -f <skill>/skill.yaml`
and pull into registry/store with `arctl pull skill <name>`; keep the lock file.

  python scripts/publish_local.py                 # publish all skills, pin them
  python scripts/publish_local.py risk-scoring    # publish and pin one skill
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from core.skill_loader import LOCK, STORE, split_frontmatter  # noqa: E402
from scripts.validate_skills import main as validate  # noqa: E402


def main(names: list[str]) -> int:
    if validate() != 0:
        print("Fix validation errors before publishing.")
        return 1
    pins = json.loads(LOCK.read_text(encoding="utf-8")) if LOCK.exists() else {}
    skills_dir = ROOT / "skills"
    targets = names or sorted(p.name for p in skills_dir.iterdir() if p.is_dir())
    for name in targets:
        src = skills_dir / name
        meta, _ = split_frontmatter((src / "SKILL.md").read_text(encoding="utf-8"))
        version = meta["version"]
        dest = STORE / name / version
        if dest.exists():
            print(f"{name}@{version} already published (versions are immutable); bump the version to change it")
        else:
            shutil.copytree(src, dest)
            print(f"published {name}@{version}")
        pins[name] = version
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    LOCK.write_text(json.dumps(dict(sorted(pins.items())), indent=2), encoding="utf-8")
    print(f"pins written to {LOCK.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
