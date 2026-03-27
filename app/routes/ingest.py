from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, HttpUrl

from app.dependencies import get_agent
from core.agent import MindArchiveAgent


router = APIRouter(prefix="/api/ingest", tags=["ingest"])


class UrlIngestRequest(BaseModel):
    url: HttpUrl
    model: str = Field(default="openai")


class TextIngestRequest(BaseModel):
    text: str = Field(min_length=1)
    model: str = Field(default="openai")
    source: str = Field(default="pasted-text")


@router.post("/url")
def ingest_url(payload: UrlIngestRequest, agent: MindArchiveAgent = Depends(get_agent)) -> dict:
    try:
        return agent.ingest_url(str(payload.url), model_name=payload.model)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/text")
def ingest_text(payload: TextIngestRequest, agent: MindArchiveAgent = Depends(get_agent)) -> dict:
    try:
        return agent.ingest_text(text=payload.text, model_name=payload.model, source=payload.source)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

