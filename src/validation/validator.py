from __future__ import annotations

from datetime import datetime

from ..models import ValidationResult


def validate_invoice(data: dict) -> ValidationResult:
    """Validate required fields, positive amounts, reasonable dates."""
    errors: list[str] = []
    warnings: list[str] = []

    # Required fields check
    for field in ("invoice_number", "vendor_name", "total"):
        if not data.get(field):
            errors.append(f"Missing required field: {field}")

    # Positive amounts
    for amount_field in ("total", "subtotal", "tax"):
        val = data.get(amount_field)
        if val is not None and isinstance(val, (int, float)) and val < 0:
            errors.append(f"{amount_field} must be non-negative, got {val}")

    # Reasonable date check
    for date_field in ("invoice_date", "due_date"):
        val = data.get(date_field)
        if val:
            try:
                dt = datetime.strptime(val, "%Y-%m-%d")
                if dt.year < 2000 or dt.year > 2100:
                    warnings.append(f"{date_field} year seems unreasonable: {dt.year}")
            except ValueError:
                warnings.append(f"{date_field} could not be parsed: {val!r}")

    return ValidationResult(is_valid=len(errors) == 0, errors=errors, warnings=warnings)
