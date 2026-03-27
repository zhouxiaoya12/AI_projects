from __future__ import annotations

import hashlib
import math
import re
from collections import Counter

from config.settings import Settings

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover - handled at runtime
    OpenAI = None  # type: ignore[assignment]


TOKEN_PATTERN = re.compile(r"\w+", re.UNICODE)


class EmbeddingService:
    """Creates embeddings with provider fallback to deterministic local vectors."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._client = None
        if (
            settings.embedding_provider == "openai"
            and settings.openai_api_key
            and OpenAI is not None
        ):
            self._client = OpenAI(
                api_key=settings.openai_api_key,
                base_url=settings.openai_base_url,
            )

    def embed(self, text: str) -> list[float]:
        if self._client is not None:
            response = self._client.embeddings.create(
                model=self.settings.embedding_model,
                input=text,
            )
            return list(response.data[0].embedding)
        return self._local_embedding(text)

    def _local_embedding(self, text: str, dimensions: int = 256) -> list[float]:
        tokens = TOKEN_PATTERN.findall(text.lower())
        counts = Counter(tokens)
        vector = [0.0] * dimensions
        for token, frequency in counts.items():
            index = int(hashlib.sha256(token.encode("utf-8")).hexdigest(), 16) % dimensions
            vector[index] += float(frequency)

        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]
