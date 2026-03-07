from __future__ import annotations

from pathlib import Path

import pdfplumber
import structlog

log = structlog.get_logger(__name__)


def extract_text_from_pdf(file_path: Path | str) -> str:
    """Extract text from PDF using pdfplumber tables + text."""
    path = Path(file_path)
    try:
        return _extract_with_pdfplumber(path)
    except Exception as exc:
        log.warning("pdf_extraction_failed", error=str(exc), path=str(path))
        return ""


def _extract_with_pdfplumber(path: Path) -> str:
    parts: list[str] = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            for table in page.extract_tables():
                for row in table:
                    if row:
                        parts.append(" | ".join(str(cell or "") for cell in row))
            text = page.extract_text()
            if text:
                parts.append(text)
    return "\n".join(parts)


def extract_markdown_from_pdf(file_path: Path | str) -> str:
    """Extract text as markdown using pymupdf4llm, fallback to pdfplumber."""
    path = Path(file_path)
    try:
        import pymupdf4llm  # type: ignore
        return pymupdf4llm.to_markdown(str(path))
    except Exception:
        return extract_text_from_pdf(path)
