from __future__ import annotations

import re

_OCR_SUBSTITUTIONS = [
    (r'(?<=\d)O(?=\d)', '0'),
    (r'(?<=\d)l(?=\d)', '1'),
]
_WHITESPACE = re.compile(r'\s+')


def clean_ocr_text(text: str) -> str:
    """Fix common OCR errors and normalize whitespace."""
    if not text:
        return text
    for pattern, replacement in _OCR_SUBSTITUTIONS:
        text = re.sub(pattern, replacement, text)
    return _WHITESPACE.sub(' ', text).strip()


def normalize_text(text: str) -> str:
    """Basic text normalization without OCR fixes."""
    if not text:
        return text
    return _WHITESPACE.sub(' ', text).strip()
