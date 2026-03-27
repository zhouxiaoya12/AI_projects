from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.dependencies import get_agent
from core.agent import MindArchiveAgent


router = APIRouter(prefix="/api/memory", tags=["memory"])


class SearchRequest(BaseModel):
    query: str = Field(min_length=1)
    limit: int = Field(default=5, ge=1, le=20)


@router.post("/search")
def search_memory(payload: SearchRequest, agent: MindArchiveAgent = Depends(get_agent)) -> dict:
    return {"matches": agent.memory_search(query=payload.query, limit=payload.limit)}


@router.get("/timeline")
def get_timeline(agent: MindArchiveAgent = Depends(get_agent)) -> dict:
    return agent.timeline_snapshot()

