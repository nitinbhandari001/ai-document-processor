import pytest
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock, MagicMock, patch
from pathlib import Path

from src.app import app
import src.app as app_module
from src.services.container import ServiceContainer
from src.services.ai import AIService
from src.services.slack import SlackService
from src.storage.document_store import DocumentStore
from src.workflow.approval import ApprovalQueue
from src.workflow.processor import DocumentProcessor
from src.config import get_settings


@pytest.fixture
def tmp_container(tmp_path):
    settings = get_settings()
    settings.upload_dir.__class__ = type(settings.upload_dir)  # just use tmp
    store = DocumentStore(tmp_path / "store")
    ai = MagicMock()
    ai.has_providers = False
    slack = MagicMock()
    slack.is_configured = False
    slack.notify_approval_needed = AsyncMock()
    queue = ApprovalQueue()
    processor = DocumentProcessor(store=store, ai_service=None)

    import dataclasses
    s = get_settings()
    # Override paths to tmp
    object.__setattr__(s, 'upload_dir', tmp_path / "uploads")
    object.__setattr__(s, 'export_dir', tmp_path / "exports")
    object.__setattr__(s, 'storage_dir', tmp_path / "store")

    container = ServiceContainer(
        ai=ai, slack=slack, store=store,
        approval_queue=queue, processor=processor, settings=s,
    )
    app_module._container = container
    yield container
    app_module._container = None


@pytest.mark.asyncio
async def test_health(tmp_container):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_stats_empty(tmp_container):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get("/stats")
    assert resp.status_code == 200
    assert resp.json()["total_documents"] == 0


@pytest.mark.asyncio
async def test_upload_pdf(tmp_container, tmp_path):
    from reportlab.pdfgen import canvas as rl_canvas
    pdf_path = tmp_path / "invoice.pdf"
    c = rl_canvas.Canvas(str(pdf_path))
    c.drawString(50, 750, "Invoice #INV-TEST-001")
    c.drawString(50, 730, "Vendor: Test Corp")
    c.drawString(50, 710, "Total: $500.00")
    c.save()

    (tmp_path / "uploads").mkdir(parents=True, exist_ok=True)
    tmp_container.settings.upload_dir.mkdir(parents=True, exist_ok=True)

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        with open(pdf_path, "rb") as f:
            resp = await client.post("/upload", files={"file": ("invoice.pdf", f, "application/pdf")})
    assert resp.status_code == 200
    data = resp.json()
    assert data["filename"] == "invoice.pdf"
    assert data["document_id"]
