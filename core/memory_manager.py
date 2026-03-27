from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

from config.settings import Settings
from memory.embeddings import EmbeddingService
from memory.vector_store import VectorStore


class MemoryManager:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.embeddings = EmbeddingService(settings)
        self.store = VectorStore(settings)

    def remember(self, text: str, metadata: dict[str, Any]) -> dict[str, Any]:
        item_id = str(uuid.uuid4())
        embedding = self.embeddings.embed(text)
        self.store.upsert(item_id=item_id, document=text, embedding=embedding, metadata=metadata)

        record = {"id": item_id, "text": text, "metadata": metadata}
        self._persist_record(record)
        return record

    def search(self, query: str, limit: int = 5) -> list[dict[str, Any]]:
        embedding = self.embeddings.embed(query)
        return self.store.query(embedding=embedding, limit=limit)

    def _persist_record(self, record: dict[str, Any]) -> None:
        path = Path(self.settings.memory_dir) / "memory_records.jsonl"
        with path.open("a", encoding="utf-8") as file_handle:
            file_handle.write(json.dumps(record, ensure_ascii=False) + "\n")
