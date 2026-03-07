import pytest
from src.models import ProcessingResult, DocumentStatus
from src.storage.document_store import DocumentStore
from src.exceptions import DocumentProcessingError


@pytest.mark.asyncio
async def test_save_and_get(tmp_path):
    store = DocumentStore(tmp_path / "store")
    result = ProcessingResult(filename="test.pdf")
    await store.save(result)
    fetched = await store.get(result.document_id)
    assert fetched.filename == "test.pdf"
