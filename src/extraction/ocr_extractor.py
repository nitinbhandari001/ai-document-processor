from __future__ import annotations

import shutil
from pathlib import Path

import structlog

log = structlog.get_logger(__name__)


def is_available() -> bool:
    """Check if Tesseract OCR is installed."""
    return shutil.which("tesseract") is not None


def extract_text_from_image(file_path: Path | str) -> str | None:
    """Extract text from image using Tesseract. Returns None if unavailable."""
    if not is_available():
        log.warning("tesseract_unavailable")
        return None
    try:
        import pytesseract
        from .image_preprocessor import preprocess_image
        img = preprocess_image(file_path)
        return pytesseract.image_to_string(img)
    except Exception as exc:
        log.warning("ocr_failed", error=str(exc))
        return None


def extract_text_from_image_bytes(data: bytes) -> str | None:
    """Extract text from image bytes. Returns None if unavailable."""
    if not is_available():
        return None
    try:
        import pytesseract
        from .image_preprocessor import preprocess_image_bytes
        img = preprocess_image_bytes(data)
        return pytesseract.image_to_string(img)
    except Exception as exc:
        log.warning("ocr_bytes_failed", error=str(exc))
        return None
