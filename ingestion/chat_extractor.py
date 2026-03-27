from __future__ import annotations

import re
from dataclasses import dataclass


CHAT_PATTERNS = (
    re.compile(r"^\s*(?P<speaker>[\w\-\s]{1,40})\s*[:：]\s*(?P<message>.+)$"),
    re.compile(r"^\[(?P<speaker>[^\]]+)\]\s*(?P<message>.+)$"),
)


@dataclass(slots=True)
class ChatMessage:
    speaker: str
    message: str


def extract_chat_messages(text: str) -> list[ChatMessage]:
    messages: list[ChatMessage] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        for pattern in CHAT_PATTERNS:
            match = pattern.match(line)
            if match:
                messages.append(
                    ChatMessage(
                        speaker=match.group("speaker").strip(),
                        message=match.group("message").strip(),
                    )
                )
                break
    return messages


def normalize_chat_transcript(messages: list[ChatMessage]) -> str:
    if not messages:
        return ""
    return "\n".join(f"{message.speaker}: {message.message}" for message in messages)
