from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from config.settings import Settings


class TimelineManager:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.path = Path(settings.timeline_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.touch(exist_ok=True)

    def add_event(self, event: dict[str, Any]) -> dict[str, Any]:
        with self.path.open("a", encoding="utf-8") as file_handle:
            file_handle.write(json.dumps(event, ensure_ascii=False) + "\n")
        return event

    def recent(self, limit: int = 10) -> list[dict[str, Any]]:
        items = self._read_all()
        return list(reversed(items[-limit:]))

    def detect_trends(self, limit: int = 50) -> list[dict[str, Any]]:
        items = self._read_all()[-limit:]
        counter: Counter[str] = Counter()
        for item in items:
            for topic in item.get("topics", []):
                counter[topic] += 1
        return [{"topic": topic, "count": count} for topic, count in counter.most_common(5)]

    def _read_all(self) -> list[dict[str, Any]]:
        with self.path.open("r", encoding="utf-8") as file_handle:
            lines = [line.strip() for line in file_handle.readlines() if line.strip()]
        return [json.loads(line) for line in lines]
