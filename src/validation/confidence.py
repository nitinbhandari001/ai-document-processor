from __future__ import annotations

from ..models import ValidationResult


def compute_confidence(
    extraction_method: str,
    validation: ValidationResult,
    used_ocr: bool = False,
) -> float:
    """Compute confidence score: LLM base=0.85, regex=0.60."""
    base = 0.85 if extraction_method == "llm" else 0.60

    if validation.is_valid and not validation.warnings:
        base = min(1.0, base + 0.10)
    elif not validation.is_valid:
        base = max(0.0, base - 0.20)
    elif validation.warnings:
        base = max(0.0, base - 0.05)

    if used_ocr:
        base = max(0.0, base - 0.10)

    return round(base, 3)
