from src.intelligence.field_mapper import merge_and_normalize


def test_merge_llm_takes_priority():
    llm = {"vendor_name": "Acme Corp", "total": 500.0}
    regex = {"vendor_name": "ACME", "invoice_number": "INV-001"}
    result = merge_and_normalize(llm, regex)
    assert result["vendor_name"] == "Acme Corp"
    assert result["invoice_number"] == "INV-001"


def test_normalize_date_and_amount():
    llm = None
    regex = {"invoice_date": "01/15/2024", "total": "1,250.00"}
    result = merge_and_normalize(llm, regex)
    assert result["invoice_date"] == "2024-01-15"
    assert result["total"] == 1250.0
