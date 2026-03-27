from __future__ import annotations

from typing import Any


def export_markdown(archive: dict[str, Any]) -> str:
    summary = archive["summary"]
    topics = "\n".join(f"- {topic}" for topic in summary.get("topics", []))
    insights = "\n".join(f"- {insight}" for insight in summary.get("insights", []))
    action_items = "\n".join(f"- {item}" for item in summary.get("action_items", []))
    return f"""# {archive['title']}

- Source: {archive['source']}
- Source Type: {archive['source_type']}
- Timestamp: {archive['timestamp']}
- Detected As Chat: {archive['detected_as_chat']}
- Provider: {summary.get('provider', 'unknown')}

## Summary
{summary.get('summary', '')}

## Topics
{topics or '- None'}

## Insights
{insights or '- None'}

## Action Items
{action_items or '- None'}

## Compressed Conversation
{summary.get('compressed_conversation', '')}

## Original Content
{archive['content']}
"""
