from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config.settings import Settings
from core.memory_manager import MemoryManager
from core.summarizer import Summarizer
from core.timeline import TimelineManager
from ingestion.text_input import ingest_text
from ingestion.url_fetcher import UrlFetcher


LOGGER = logging.getLogger(__name__)


class MindArchiveAgent:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.url_fetcher = UrlFetcher(settings)
        self.summarizer = Summarizer(settings)
        self.memory_manager = MemoryManager(settings)
        self.timeline = TimelineManager(settings)

    def ingest_url(self, url: str, model_name: str) -> dict[str, Any]:
        ingestion_result = self.url_fetcher.fetch(url)
        return self._process_content(
            content=ingestion_result.cleaned_text,
            title=ingestion_result.title,
            source=ingestion_result.source,
            source_type=ingestion_result.source_type,
            model_name=model_name,
            detected_as_chat=ingestion_result.detected_as_chat,
            raw_payload={"html": ingestion_result.raw_html},
        )

    def ingest_text(self, text: str, model_name: str, source: str = "pasted-text") -> dict[str, Any]:
        ingestion_result = ingest_text(text, source=source)
        return self._process_content(
            content=ingestion_result.cleaned_text,
            title=ingestion_result.title,
            source=ingestion_result.source,
            source_type=ingestion_result.source_type,
            model_name=model_name,
            detected_as_chat=ingestion_result.detected_as_chat,
            raw_payload={"text": text},
        )

    def _process_content(
        self,
        content: str,
        title: str,
        source: str,
        source_type: str,
        model_name: str,
        detected_as_chat: bool,
        raw_payload: dict[str, Any],
    ) -> dict[str, Any]:
        LOGGER.info("Processing content from %s", source)
        summary = self.summarizer.summarize(content, model_name=model_name)
        timestamp = datetime.now(timezone.utc).isoformat()
        archive = {
            "title": title,
            "source": source,
            "source_type": source_type,
            "detected_as_chat": detected_as_chat,
            "timestamp": timestamp,
            "content": content,
            "summary": summary,
        }

        self._persist_snapshot(source_type=source_type, payload=raw_payload, timestamp=timestamp)
        self._persist_processed_archive(archive)

        memory_record = self.memory_manager.remember(
            text=str(summary.get("compressed_conversation", content[:800])),
            metadata={
                "title": title,
                "source": source,
                "source_type": source_type,
                "timestamp": timestamp,
                "topics": summary.get("topics", []),
            },
        )

        timeline_event = self.timeline.add_event(
            {
                "timestamp": timestamp,
                "source": source,
                "title": title,
                "topics": summary.get("topics", []),
                "summary": summary.get("summary", ""),
                "provider": summary.get("provider", model_name),
            }
        )

        return {
            "archive": archive,
            "memory_record": memory_record,
            "timeline_event": timeline_event,
            "recent_timeline": self.timeline.recent(limit=5),
            "trends": self.timeline.detect_trends(limit=30),
        }

    def memory_search(self, query: str, limit: int = 5) -> list[dict[str, Any]]:
        return self.memory_manager.search(query=query, limit=limit)

    def timeline_snapshot(self) -> dict[str, Any]:
        return {
            "recent": self.timeline.recent(limit=10),
            "trends": self.timeline.detect_trends(limit=50),
        }

    def _persist_snapshot(self, source_type: str, payload: dict[str, Any], timestamp: str) -> None:
        path = Path(self.settings.raw_data_dir) / f"{timestamp.replace(':', '-')}-{source_type}.json"
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    def _persist_processed_archive(self, archive: dict[str, Any]) -> None:
        path = Path(self.settings.processed_data_dir) / f"{archive['timestamp'].replace(':', '-')}.json"
        path.write_text(json.dumps(archive, ensure_ascii=False, indent=2), encoding="utf-8")
