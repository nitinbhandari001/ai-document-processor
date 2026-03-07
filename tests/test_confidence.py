from src.validation.confidence import compute_confidence
from src.models import ValidationResult


def test_llm_valid_high_confidence():
    vr = ValidationResult(is_valid=True, errors=[], warnings=[])
    score = compute_confidence("llm", vr)
    assert score >= 0.90


def test_regex_invalid_low_confidence():
    vr = ValidationResult(is_valid=False, errors=["Missing vendor_name"])
    score = compute_confidence("regex", vr)
    assert score < 0.50
