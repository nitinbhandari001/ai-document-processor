from pathlib import Path
from src.models import ProcessingResult, DocumentType, DocumentStatus
from src.workflow.exporter import export_to_json, export_batch_to_csv


def test_export_json(tmp_path):
    result = ProcessingResult(
        filename="inv.pdf",
        document_type=DocumentType.INVOICE,
        status=DocumentStatus.APPROVED,
        extracted_data={"invoice_number": "INV-001", "total": 100.0},
    )
    out = export_to_json(result, tmp_path / "output.json")
    assert out.exists()
    import json
    data = json.loads(out.read_text())
    assert data["filename"] == "inv.pdf"


def test_export_batch_csv(tmp_path):
    results = [
        ProcessingResult(filename="a.pdf", extracted_data={"total": 100.0}),
        ProcessingResult(filename="b.pdf", extracted_data={"total": 200.0}),
    ]
    out = export_batch_to_csv(results, tmp_path / "batch.csv")
    assert out.exists()
    lines = out.read_text().splitlines()
    assert len(lines) == 3  # header + 2 rows
