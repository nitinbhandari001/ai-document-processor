import pytest
from unittest.mock import AsyncMock, MagicMock
from src.intelligence.llm_extractor import extract_with_llm


@pytest.mark.asyncio
async def test_extract_returns_none_when_no_providers():
    ai = MagicMock()
    ai.has_providers = False
    result = await extract_with_llm("some text", ai)
    assert result is None


@pytest.mark.asyncio
async def test_extract_parses_json_response():
    ai = MagicMock()
    ai.has_providers = True
    ai.call_llm = AsyncMock(return_value='{"invoice_number": "INV-001", "total": 100.0}')
    result = await extract_with_llm("invoice text", ai)
    assert result is not None
    assert result["invoice_number"] == "INV-001"
    assert result["total"] == 100.0
