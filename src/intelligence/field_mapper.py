from __future__ import annotations

import re
from datetime import datetime


_DATE_FORMATS = [
    "%Y-%m-%d",
    "%m/%d/%Y",
    "%d/%m/%Y",
    "%m-%d-%Y",
    "%d-%m-%Y",
    "%m/%d/%y",
    "%d/%m/%y",
    "%B %d, %Y",
    "%b %d, %Y",
]


def _normalize_date(value: str) -> str:
    """Convert date string to ISO format YYYY-MM-DD."""
    if not value:
        return ""
    value = value.strip()
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(value, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return value


def _normalize_amount(value) -> float:
    """Convert amount string/number to float."""
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        cleaned = re.sub(r'[,$\s]', '', value)
        try:
            return float(cleaned)
        except ValueError:
            return 0.0
    return 0.0


def merge_and_normalize(llm_data: dict | None, regex_data: dict) -> dict:
    """Merge LLM + regex results, LLM takes priority, normalize dates and amounts."""
    merged = dict(regex_data)
    if llm_data:
        for key, value in llm_data.items():
            if value not in (None, "", [], {}):
                merged[key] = value

    # Normalize date fields
    for date_field in ("invoice_date", "due_date", "effective_date", "expiry_date", "date"):
        if date_field in merged and isinstance(merged[date_field], str):
            merged[date_field] = _normalize_date(merged[date_field])

    # Normalize amount fields
    for amount_field in ("total", "subtotal", "tax", "value"):
        if amount_field in merged:
            merged[amount_field] = _normalize_amount(merged[amount_field])

    # Normalize line item amounts
    if "line_items" in merged and isinstance(merged["line_items"], list):
        normalized_items = []
        for item in merged["line_items"]:
            if isinstance(item, dict):
                item = dict(item)
                for af in ("quantity", "unit_price", "amount"):
                    if af in item:
                        item[af] = _normalize_amount(item[af])
            normalized_items.append(item)
        merged["line_items"] = normalized_items

    return merged
