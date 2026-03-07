from __future__ import annotations

from enum import StrEnum
from pathlib import Path

import pdfplumber


class FileType(StrEnum):
    DIGITAL_PDF = "digital_pdf"
    SCANNED_PDF = "scanned_pdf"
    IMAGE = "image"
    UNKNOWN = "unknown"


_PDF_MAGIC = b"%PDF"
_PNG_MAGIC = b"\x89PNG"
_JPEG_MAGIC = b"\xff\xd8\xff"
_MIN_TEXT_CHARS = 50


def detect_file_type(file_path: Path | str) -> FileType:
    path = Path(file_path)
    with open(path, "rb") as f:
        header = f.read(8)
    if header.startswith(_PDF_MAGIC):
        return _classify_pdf(path)
    if header.startswith(_PNG_MAGIC) or header[:3] == _JPEG_MAGIC:
        return FileType.IMAGE
    return FileType.UNKNOWN


def _classify_pdf(path: Path) -> FileType:
    try:
        with pdfplumber.open(path) as pdf:
            total_chars = sum(
                len(page.extract_text() or "") for page in pdf.pages[:3]
            )
        return FileType.DIGITAL_PDF if total_chars >= _MIN_TEXT_CHARS else FileType.SCANNED_PDF
    except Exception:
        return FileType.DIGITAL_PDF
