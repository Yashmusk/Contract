"""Run log: records which skill versions ran, so every run is auditable."""
from __future__ import annotations

import json
import time
from pathlib import Path


class RunLog:
    def __init__(self) -> None:
        self.started = time.strftime("%Y-%m-%dT%H:%M:%S")
        self.skills_used: dict[str, str] = {}
        self.events: list[dict] = []

    def skill(self, name: str, version: str) -> None:
        self.skills_used[name] = version

    def event(self, agent: str, message: str, **extra) -> None:
        e = {"t": time.strftime("%H:%M:%S"), "agent": agent, "message": message, **extra}
        self.events.append(e)
        print(f"[{agent}] {message}")

    def save(self, path: Path) -> None:
        path.write_text(
            json.dumps({"started": self.started, "skills_used": self.skills_used, "events": self.events}, indent=2),
            encoding="utf-8",
        )
