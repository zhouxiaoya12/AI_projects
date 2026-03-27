from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timezone
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

from config.settings import Settings
from ingestion.chat_extractor import extract_chat_messages, normalize_chat_transcript


LOGGER = logging.getLogger(__name__)


@dataclass(slots=True)
class UrlIngestionResult:
    source_type: str
    source: str
    title: str
    cleaned_text: str
    raw_html: str
    detected_as_chat: bool
    extracted_at: str


class UrlFetcher:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def fetch(self, url: str) -> UrlIngestionResult:
        LOGGER.info("Fetching URL content from %s", url)
        response = requests.get(
            url,
            timeout=self.settings.request_timeout_seconds,
            headers={
                "User-Agent": (
                    "mind-archive-agent/1.0 "
                    "(https://example.local; compatible; content summarizer)"
                )
            },
        )
        response.raise_for_status()
        html = response.text
        title, content = self._extract_readable_content(html, url)
        messages = extract_chat_messages(content)
        detected_as_chat = bool(messages) or self._looks_like_chat(url, content)
        cleaned_text = normalize_chat_transcript(messages) if messages else content
        return UrlIngestionResult(
            source_type="url",
            source=url,
            title=title,
            cleaned_text=cleaned_text.strip(),
            raw_html=html,
            detected_as_chat=detected_as_chat,
            extracted_at=datetime.now(timezone.utc).isoformat(),
        )

    def _extract_readable_content(self, html: str, url: str) -> tuple[str, str]:
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style", "noscript", "iframe", "svg"]):
            tag.decompose()

        title = soup.title.string.strip() if soup.title and soup.title.string else urlparse(url).netloc
        candidates = soup.select("article, main, .content, .post, .article-body")
        if candidates:
            text = "\n".join(candidate.get_text("\n", strip=True) for candidate in candidates)
        else:
            text = soup.get_text("\n", strip=True)

        lines = [line.strip() for line in text.splitlines() if line.strip()]
        deduped_lines: list[str] = []
        seen: set[str] = set()
        for line in lines:
            if line not in seen:
                deduped_lines.append(line)
                seen.add(line)
        readable = "\n".join(deduped_lines)
        return title, readable

    def _looks_like_chat(self, url: str, content: str) -> bool:
        lowered = f"{url}\n{content[:2000]}".lower()
        hints = ("chat", "conversation", "assistant", "user:", "speaker", "thread")
        return sum(1 for hint in hints if hint in lowered) >= 2
