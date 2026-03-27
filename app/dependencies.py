from __future__ import annotations

from functools import lru_cache

from config.settings import get_settings
from core.agent import MindArchiveAgent


@lru_cache(maxsize=1)
def get_agent() -> MindArchiveAgent:
    return MindArchiveAgent(get_settings())
