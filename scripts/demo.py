"""Process all sample documents, show results, and export."""
from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import get_settings
from src.services.container import create_services
from src.workflow.exporter import export_batch_to_csv, export_to_json


async def main():
    sample_dir = Path(__file__).parent.parent / "sample_docs"
    if not sample_dir.exists() or not any(sample_dir.iterdir()):
        print("Sample docs not found. Generating...")
        import subprocess
        subprocess.run([sys.executable, str(Path(__file__).parent / "generate_sample_docs.py")])

    settings = get_settings()
    container = create_services(settings)
    export_dir = Path(__file__).parent.parent / "exports"
    export_dir.mkdir(parents=True, exist_ok=True)

    files = sorted(sample_dir.glob("*.*"))
    if not files:
        print("No sample documents found.")
        return

    print(f"\nAI Document Processor — Demo")
    print(f"{'='*50}")
    print(f"Processing {len(files)} sample documents...\n")

    results = []
    for file in files:
        print(f"Processing: {file.name}")
        result = await container.processor.process(file, file.name)
        results.append(result)

        print(f"  Status:      {result.status}")
        print(f"  Type:        {result.document_type}")
        print(f"  Method:      {result.extraction_method}")
        print(f"  Confidence:  {result.confidence_score:.1%}")
        if result.extracted_data.get("invoice_number"):
            print(f"  Invoice #:   {result.extracted_data['invoice_number']}")
        if result.extracted_data.get("vendor_name"):
            print(f"  Vendor:      {result.extracted_data['vendor_name']}")
        if result.extracted_data.get("total"):
            print(f"  Total:       ${result.extracted_data['total']:,.2f}")
        if result.validation.errors:
            print(f"  Errors:      {result.validation.errors}")
        print()

    # Export
    batch_csv = export_dir / "demo_batch.csv"
    export_batch_to_csv(results, batch_csv)
    print(f"Batch CSV exported: {batch_csv}")

    for result in results:
        json_path = export_dir / f"{result.document_id[:8]}_{result.filename}.json"
        export_to_json(result, json_path)

    print(f"\nSummary: {len(results)} documents processed")
    by_status = {}
    for r in results:
        by_status[r.status] = by_status.get(r.status, 0) + 1
    for status, count in by_status.items():
        print(f"  {status}: {count}")

    avg_confidence = sum(r.confidence_score for r in results) / len(results)
    print(f"\nAverage confidence: {avg_confidence:.1%}")
    print(f"\nExports saved to: {export_dir}/")
    print("\nTo start the API server:")
    print("  uvicorn src.app:app --port 8008")
    print("  Then visit: http://localhost:8008/docs")


if __name__ == "__main__":
    asyncio.run(main())
