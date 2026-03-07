import pytest
from src.models import ProcessingResult, DocumentStatus
from src.workflow.approval import ApprovalQueue


@pytest.mark.asyncio
async def test_submit_and_list():
    q = ApprovalQueue()
    result = ProcessingResult(filename="test.pdf")
    await q.submit(result)
    pending = await q.list_pending()
    assert len(pending) == 1
    assert pending[0].status == DocumentStatus.AWAITING_APPROVAL


@pytest.mark.asyncio
async def test_approve_removes_from_queue():
    q = ApprovalQueue()
    result = ProcessingResult(filename="test.pdf")
    await q.submit(result)
    approved = await q.approve(result.document_id)
    assert approved.status == DocumentStatus.APPROVED
    pending = await q.list_pending()
    assert len(pending) == 0
