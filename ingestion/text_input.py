from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from ingestion.chat_extractor import extract_chat_messages, normalize_chat_transcript


@dataclass(slots=True)
class TextIngestionResult:
    source_type: str
    source: str
    title: str
    cleaned_text: str
    detected_as_chat: bool
    extracted_at: str


def ingest_text(raw_text: str, source: str = "pasted-text") -> TextIngestionResult:
    cleaned = raw_text.strip()
    messages = extract_chat_messages(cleaned)
    normalized = normalize_chat_transcript(messages)
    detected_as_chat = bool(messages)
    return TextIngestionResult(
        source_type="text",
        source=source,
        title="Pasted Text",
        cleaned_text=normalized if detected_as_chat else cleaned,
        detected_as_chat=detected_as_chat,
        extracted_at=datetime.now(timezone.utc).isoformat(),
    )
