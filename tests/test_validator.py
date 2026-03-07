from src.validation.validator import validate_invoice


def test_valid_invoice():
    data = {"invoice_number": "INV-001", "vendor_name": "Acme", "total": 100.0}
    result = validate_invoice(data)
    assert result.is_valid
    assert result.errors == []


def test_missing_required_fields():
    data = {"invoice_number": "INV-001"}
    result = validate_invoice(data)
    assert not result.is_valid
    assert any("vendor_name" in e for e in result.errors)
    assert any("total" in e for e in result.errors)
