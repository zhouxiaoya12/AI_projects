from __future__ import annotations

from io import BytesIO

import markdown2
from xhtml2pdf import pisa


def export_pdf(markdown_text: str) -> bytes:
    html = markdown2.markdown(markdown_text)
    pdf_buffer = BytesIO()
    pisa_status = pisa.CreatePDF(src=html, dest=pdf_buffer)
    if pisa_status.err:
        raise ValueError("Failed to generate PDF export")
    return pdf_buffer.getvalue()
