from __future__ import annotations

import logging
import re
from collections import Counter

from config.settings import Settings
from core.model_router import ModelRouter


LOGGER = logging.getLogger(__name__)
WORD_PATTERN = re.compile(r"\w+", re.UNICODE)
STOPWORDS = {
    "the",
    "a",
    "an",
    "to",
    "and",
    "or",
    "of",
    "in",
    "on",
    "for",
    "is",
    "are",
    "with",
    "that",
    "this",
    "it",
    "be",
    "as",
    "by",
    "from",
}


class Summarizer:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.router = ModelRouter(settings)

    def summarize(self, text: str, model_name: str) -> dict[str, object]:
        trimmed_text = text[: self.settings.max_summary_chars]
        prompt = self._build_prompt(trimmed_text)
        try:
            result = self.router.summarize(model_name=model_name, prompt=prompt)
            result["provider"] = model_name
            return result
        except Exception:
            LOGGER.info("Falling back to local summarization logic")
            return self._fallback_summary(trimmed_text, model_name)

    def _build_prompt(self, text: str) -> str:
        return (
            "You are an expert memory archivist. Read the content and return valid JSON with "
            "keys: topics (array of strings), insights (array of strings), action_items "
            "(array of strings), compressed_conversation (string), summary (string). "
            "Do not add markdown fences.\n\n"
            f"CONTENT:\n{text}"
        )

    def _fallback_summary(self, text: str, model_name: str) -> dict[str, object]:
        paragraphs = [paragraph.strip() for paragraph in text.split("\n") if paragraph.strip()]
        sentences = re.split(r"(?<=[.!?。！？])\s+", text)
        clean_sentences = [sentence.strip() for sentence in sentences if sentence.strip()]
        topics = self._extract_topics(text)
        insights = clean_sentences[:3] or paragraphs[:3] or ["No clear insight extracted."]
        action_items = [
            sentence
            for sentence in clean_sentences
            if any(token in sentence.lower() for token in ("todo", "next", "action", "follow up", "need to", "should"))
        ][:5]
        if not action_items:
            action_items = ["Review the summary and decide whether to persist or refine it."]

        compressed = " ".join(clean_sentences[:5])[:800] or text[:800]
        summary = " ".join(clean_sentences[:2])[:320] or (paragraphs[0][:320] if paragraphs else "")
        return {
            "topics": topics,
            "insights": insights,
            "action_items": action_items,
            "compressed_conversation": compressed,
            "summary": summary,
            "provider": f"{model_name}-fallback",
        }

    def _extract_topics(self, text: str) -> list[str]:
        tokens = [token.lower() for token in WORD_PATTERN.findall(text)]
        filtered = [token for token in tokens if len(token) > 3 and token not in STOPWORDS]
        counter = Counter(filtered)
        return [topic for topic, _ in counter.most_common(5)] or ["general"]
