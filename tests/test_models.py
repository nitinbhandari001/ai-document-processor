from src.models import DocumentType, DocumentStatus, LineItem, ProcessingResult


def test_line_item_defaults():
    item = LineItem()
    assert item.quantity == 1.0
    assert item.amount == 0.0


def test_processing_result_has_id():
    result = ProcessingResult(filename="test.pdf")
    assert result.document_id
    assert result.status == DocumentStatus.PENDING
    assert result.document_type == DocumentType.UNKNOWN
