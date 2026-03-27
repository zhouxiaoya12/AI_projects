from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.dependencies import get_agent
from core.agent import MindArchiveAgent


router = APIRouter(prefix="/api/summarize", tags=["summarize"])


class SummarizeRequest(BaseModel):
    text: str = Field(min_length=1)
    model: str = Field(default="openai")


@router.post("")
def summarize_only(payload: SummarizeRequest, agent: MindArchiveAgent = Depends(get_agent)) -> dict:
    return agent.ingest_text(text=payload.text, model_name=payload.model, source="summarize-only")

