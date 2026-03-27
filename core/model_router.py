from __future__ import annotations

import json
import logging
from typing import Any

from config.settings import Settings

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover - handled at runtime
    OpenAI = None  # type: ignore[assignment]


LOGGER = logging.getLogger(__name__)


class ModelRouter:
    """Routes summary requests to the configured provider."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def summarize(self, model_name: str, prompt: str) -> dict[str, Any]:
        normalized = model_name.lower()
        if OpenAI is None:
            raise RuntimeError("OpenAI SDK is not installed")

        if normalized == "openai" and self.settings.openai_api_key:
            return self._call_openai(
                api_key=self.settings.openai_api_key,
                base_url=self.settings.openai_base_url,
                model=self.settings.openai_model,
                prompt=prompt,
            )
        if normalized == "deepseek" and self.settings.deepseek_api_key:
            return self._call_openai(
                api_key=self.settings.deepseek_api_key,
                base_url=self.settings.deepseek_base_url,
                model=self.settings.deepseek_model,
                prompt=prompt,
            )
        if normalized == "kimi" and self.settings.kimi_api_key:
            return self._call_openai(
                api_key=self.settings.kimi_api_key,
                base_url=self.settings.kimi_base_url,
                model=self.settings.kimi_model,
                prompt=prompt,
            )

        LOGGER.warning(
            "Provider %s is unavailable or missing credentials. Falling back to local summarizer.",
            model_name,
        )
        raise RuntimeError("ProviderUnavailable")

    def _call_openai(
        self,
        api_key: str,
        base_url: str | None,
        model: str,
        prompt: str,
    ) -> dict[str, Any]:
        client = OpenAI(api_key=api_key, base_url=base_url)
        response = client.responses.create(
            model=model,
            input=prompt,
            temperature=0.2,
        )
        content = response.output_text
        try:
            return json.loads(content)
        except json.JSONDecodeError as exc:
            LOGGER.exception("Model response was not valid JSON")
            raise ValueError("Failed to parse structured model output") from exc
