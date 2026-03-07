from __future__ import annotations

import json
import re

import structlog

from ..services.ai import AIService

log = structlog.get_logger(__name__)

_INVOICE_SCHEMA = """{
  "invoice_number": "string",
  "invoice_date": "YYYY-MM-DD",
  "due_date": "YYYY-MM-DD",
  "vendor_name": "string",
  "vendor_address": "string",
  "customer_name": "string",
  "customer_address": "string",
  "line_items": [{"description": "string", "quantity": number, "unit_price": number, "amount": number}],
  "subtotal": number,
  "tax": number,
  "total": number,
  "currency": "USD",
  "notes": "string"
}"""

_SYSTEM_PROMPT = (
    "You are a document data extraction expert. Extract structured data from the provided "
    "document text and return ONLY valid JSON matching the schema. No markdown fences, no explanation."
)


def _parse_json(text: str) -> dict | None:
    text = text.strip()
    # Strip markdown fences if present
    text = re.sub(r'^```(?:json)?\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None


async def extract_with_llm(text: str, ai_service: AIService) -> dict | None:
    """Extract invoice fields using LLM. Returns dict or None if LLM unavailable/fails."""
    if not ai_service.has_providers:
        return None

    user_prompt = f"Extract invoice data from this document text:\n\n{text}\n\nSchema:\n{_INVOICE_SCHEMA}"

    result = await ai_service.call_llm(_SYSTEM_PROMPT, user_prompt)
    if not result:
        return None

    parsed = _parse_json(result)
    if parsed is None:
        # Retry once
        log.warning("llm_json_parse_failed_retrying")
        result2 = await ai_service.call_llm(
            _SYSTEM_PROMPT,
            f"Return ONLY valid JSON. Previous response was not valid JSON.\n{user_prompt}",
        )
        if result2:
            parsed = _parse_json(result2)

    return parsed
