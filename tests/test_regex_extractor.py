from src.intelligence.regex_extractor import extract_with_regex


def test_extracts_invoice_number():
    text = "Invoice #INV-2024-001\nDate: 01/15/2024\nTotal: $1,250.00"
    result = extract_with_regex(text)
    assert "invoice_number" in result
    assert "INV-2024-001" in result["invoice_number"]


def test_extracts_total():
    text = "Subtotal: $1,000.00\nTax: $80.00\nTotal: $1,080.00"
    result = extract_with_regex(text)
    assert "total" in result
    assert "1,080.00" in result["total"] or "1080" in result["total"]
