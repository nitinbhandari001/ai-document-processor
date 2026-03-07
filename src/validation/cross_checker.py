from __future__ import annotations

_TOLERANCE = 0.02  # 2% tolerance for floating point / rounding


def check_line_items_sum(data: dict) -> list[str]:
    """Check that line items sum ≈ subtotal and subtotal+tax ≈ total."""
    warnings: list[str] = []
    line_items = data.get("line_items", [])
    subtotal = data.get("subtotal", 0.0) or 0.0
    tax = data.get("tax", 0.0) or 0.0
    total = data.get("total", 0.0) or 0.0

    if line_items and subtotal > 0:
        items_sum = sum(
            float(item.get("amount", 0) or 0)
            for item in line_items
            if isinstance(item, dict)
        )
        if items_sum > 0:
            diff = abs(items_sum - subtotal)
            if diff > max(subtotal * _TOLERANCE, 0.01):
                warnings.append(
                    f"Line items sum ({items_sum:.2f}) differs from subtotal ({subtotal:.2f})"
                )

    if total > 0 and subtotal > 0:
        expected_total = subtotal + tax
        diff = abs(expected_total - total)
        if diff > max(total * _TOLERANCE, 0.01):
            warnings.append(
                f"subtotal+tax ({expected_total:.2f}) differs from total ({total:.2f})"
            )

    return warnings
