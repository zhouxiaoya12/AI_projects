from __future__ import annotations

import json
import logging
import math
from pathlib import Path
from typing import Any

from config.settings import Settings

try:
    import chromadb
except ImportError:  # pragma: no cover - handled at runtime
    chromadb = None  # type: ignore[assignment]


LOGGER = logging.getLogger(__name__)


class VectorStore:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._fallback_path = Path(settings.memory_dir) / "fallback_vectors.jsonl"
        self._client = None
        self._collection = None
        if settings.vector_backend == "chroma" and chromadb is not None:
            self._client = chromadb.PersistentClient(path=str(settings.chroma_dir))
            self._collection = self._client.get_or_create_collection(
                name="mind_archive_memory",
                metadata={"hnsw:space": "cosine"},
            )

    def upsert(
        self,
        item_id: str,
        document: str,
        embedding: list[float],
        metadata: dict[str, Any],
    ) -> None:
        LOGGER.info("Upserting document %s into vector store", item_id)
        if self._collection is not None:
            self._collection.upsert(
                ids=[item_id],
                documents=[document],
                embeddings=[embedding],
                metadatas=[self._prepare_metadata(metadata)],
            )
            return

        record = {
            "id": item_id,
            "document": document,
            "embedding": embedding,
            "metadata": metadata,
        }
        with self._fallback_path.open("a", encoding="utf-8") as file_handle:
            file_handle.write(json.dumps(record, ensure_ascii=False) + "\n")

    def query(self, embedding: list[float], limit: int = 5) -> list[dict[str, Any]]:
        LOGGER.info("Querying vector store for %s result(s)", limit)
        if self._collection is not None:
            result = self._collection.query(
                query_embeddings=[embedding],
                n_results=limit,
                include=["documents", "metadatas", "distances"],
            )

            ids = result.get("ids", [[]])[0]
            documents = result.get("documents", [[]])[0]
            metadatas = result.get("metadatas", [[]])[0]
            distances = result.get("distances", [[]])[0]

            matches: list[dict[str, Any]] = []
            for item_id, document, metadata, distance in zip(ids, documents, metadatas, distances, strict=False):
                matches.append(
                    {
                        "id": item_id,
                        "document": document,
                        "metadata": self._restore_metadata(metadata or {}),
                        "distance": distance,
                        "score": max(0.0, 1.0 - float(distance)),
                    }
                )
            return matches

        if not self._fallback_path.exists():
            return []

        records = []
        with self._fallback_path.open("r", encoding="utf-8") as file_handle:
            for line in file_handle:
                line = line.strip()
                if line:
                    records.append(json.loads(line))

        scored = []
        for record in records:
            score = self._cosine_similarity(embedding, record.get("embedding", []))
            scored.append(
                {
                    "id": record.get("id"),
                    "document": record.get("document", ""),
                    "metadata": record.get("metadata", {}),
                    "distance": 1.0 - score,
                    "score": score,
                }
            )
        scored.sort(key=lambda item: item["score"], reverse=True)
        return scored[:limit]

    def _prepare_metadata(self, metadata: dict[str, Any]) -> dict[str, str | int | float | bool | None]:
        prepared: dict[str, str | int | float | bool | None] = {}
        for key, value in metadata.items():
            if isinstance(value, (str, int, float, bool)) or value is None:
                prepared[key] = value
            else:
                prepared[key] = json.dumps(value, ensure_ascii=False)
        return prepared

    def _restore_metadata(self, metadata: dict[str, Any]) -> dict[str, Any]:
        restored: dict[str, Any] = {}
        for key, value in metadata.items():
            if isinstance(value, str):
                stripped = value.strip()
                if stripped.startswith("[") or stripped.startswith("{"):
                    try:
                        restored[key] = json.loads(value)
                        continue
                    except json.JSONDecodeError:
                        pass
            restored[key] = value
        return restored

    def _cosine_similarity(self, left: list[float], right: list[float]) -> float:
        if not left or not right or len(left) != len(right):
            return 0.0
        numerator = sum(a * b for a, b in zip(left, right, strict=False))
        left_norm = math.sqrt(sum(value * value for value in left)) or 1.0
        right_norm = math.sqrt(sum(value * value for value in right)) or 1.0
        return max(0.0, numerator / (left_norm * right_norm))
