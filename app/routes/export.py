from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel

from exporters.docx_exporter import export_docx
from exporters.markdown_exporter import export_markdown
from exporters.pdf_exporter import export_pdf


router = APIRouter(prefix="/api/export", tags=["export"])


class ExportRequest(BaseModel):
    archive: dict
    format: Literal["markdown", "pdf", "docx"]


@router.post("")
def export_archive(payload: ExportRequest) -> Response:
    try:
        markdown = export_markdown(payload.archive)
        if payload.format == "markdown":
            return Response(
                content=markdown,
                media_type="text/markdown",
                headers={"Content-Disposition": "attachment; filename=archive.md"},
            )
        if payload.format == "pdf":
            return Response(
                content=export_pdf(markdown),
                media_type="application/pdf",
                headers={"Content-Disposition": "attachment; filename=archive.pdf"},
            )
        return Response(
            content=export_docx(markdown),
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={"Content-Disposition": "attachment; filename=archive.docx"},
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
