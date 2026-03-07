from __future__ import annotations

import csv
import json
from pathlib import Path

import structlog

from ..exceptions import ExportError
from ..models import ProcessingResult

log = structlog.get_logger(__name__)


def export_to_json(result: ProcessingResult, output_path: Path) -> Path:
    """Export a single document result to JSON."""
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        data = result.model_dump(mode="json")
        output_path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
        log.info("exported_json", path=str(output_path))
        return output_path
    except Exception as exc:
        raise ExportError(f"JSON export failed: {exc}") from exc


def export_to_csv(result: ProcessingResult, output_path: Path) -> Path:
    """Export a single document result to CSV (one row)."""
    return export_batch_to_csv([result], output_path)


def export_batch_to_csv(results: list[ProcessingResult], output_path: Path) -> Path:
    """Export multiple document results to CSV — one row per document."""
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        fieldnames = [
            "document_id", "filename", "document_type", "status",
            "confidence_score", "extraction_method",
            "invoice_number", "vendor_name", "total", "currency",
            "invoice_date", "due_date", "line_items_json",
            "created_at", "error_message",
        ]
        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for result in results:
                d = result.extracted_data
                row = {
                    "document_id": result.document_id,
                    "filename": result.filename,
                    "document_type": result.document_type,
                    "status": result.status,
                    "confidence_score": result.confidence_score,
                    "extraction_method": result.extraction_method,
                    "invoice_number": d.get("invoice_number", ""),
                    "vendor_name": d.get("vendor_name", ""),
                    "total": d.get("total", ""),
                    "currency": d.get("currency", "USD"),
                    "invoice_date": d.get("invoice_date", ""),
                    "due_date": d.get("due_date", ""),
                    "line_items_json": json.dumps(d.get("line_items", []), default=str),
                    "created_at": str(result.created_at),
                    "error_message": result.error_message,
                }
                writer.writerow(row)
        log.info("exported_csv", path=str(output_path), count=len(results))
        return output_path
    except Exception as exc:
        raise ExportError(f"CSV export failed: {exc}") from exc
