import pytest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock
from src.storage.document_store import DocumentStore
from src.workflow.processor import DocumentProcessor
from src.models import DocumentStatus


@pytest.mark.asyncio
async def test_process_image_file(tmp_path):
    """Process a PNG file — OCR unavailable returns empty text, falls back to regex."""
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (200, 100), color="white")
    draw = ImageDraw.Draw(img)
    draw.text((10, 40), "Invoice #INV-001 Total: $100", fill="black")
    img_path = tmp_path / "receipt.png"
    img.save(img_path)

    store = DocumentStore(tmp_path / "store")
    processor = DocumentProcessor(store, ai_service=None)
    result = await processor.process(img_path, "receipt.png")
    assert result.status in (DocumentStatus.AWAITING_APPROVAL, DocumentStatus.ERROR)
    assert result.document_id


@pytest.mark.asyncio
async def test_process_unknown_file(tmp_path):
    """Unknown file type should still produce a result (not raise)."""
    f = tmp_path / "data.bin"
    f.write_bytes(b"\x00\x01\x02\x03" * 100)

    store = DocumentStore(tmp_path / "store")
    processor = DocumentProcessor(store, ai_service=None)
    result = await processor.process(f, "data.bin")
    assert result.document_id
