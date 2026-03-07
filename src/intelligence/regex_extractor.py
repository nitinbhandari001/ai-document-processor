from __future__ import annotations

import re

_PATTERNS = {
    "invoice_number": [
        r'(?i)invoice\s*(?:#|no\.?|number)?\s*[:\-]?\s*([A-Z0-9\-/]+)',
        r'(?i)inv[.\-\s]*([A-Z0-9\-/]+)',
    ],
    "invoice_date": [
        r'(?i)(?:invoice\s*date|date\s*of\s*invoice)[:\s]+(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4})',
        r'(?i)date[:\s]+(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4})',
        r'(\d{4}-\d{2}-\d{2})',
    ],
    "due_date": [
        r'(?i)due\s*(?:date|by)[:\s]+(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4})',
        r'(?i)payment\s*due[:\s]+(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4})',
    ],
    "total": [
        r'(?i)(?<!sub)total[:\s]*\$?\s*([\d,]+\.?\d*)',
        r'(?i)(?:amount\s*due|balance\s*due)[:\s]*\$?\s*([\d,]+\.?\d*)',
        r'(?i)grand\s*total[:\s]*\$?\s*([\d,]+\.?\d*)',
    ],
    "subtotal": [
        r'(?i)sub\s*total[:\s]*\$?\s*([\d,]+\.?\d*)',
        r'(?i)subtotal[:\s]*\$?\s*([\d,]+\.?\d*)',
    ],
    "tax": [
        r'(?i)(?:tax|vat|gst)[:\s]*\$?\s*([\d,]+\.?\d*)',
        r'(?i)(?:tax|vat)\s+\d+%[:\s]*\$?\s*([\d,]+\.?\d*)',
    ],
    "vendor_name": [
        r'(?i)(?:from|vendor|supplier|bill\s*from)[:\s]+([A-Za-z0-9\s,\.&]+?)(?:\n|$)',
    ],
}


def extract_with_regex(text: str) -> dict:
    """Extract fields using regex patterns. Returns partial dict with matched fields."""
    result: dict = {}
    for field, patterns in _PATTERNS.items():
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                result[field] = match.group(1).strip()
                break
    return result
