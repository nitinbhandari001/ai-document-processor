"""Batch process a directory of documents."""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import get_settings
from src.services.container import create_services
from src.workflow.exporter import export_batch_to_csv


async def batch_process(input_dir: Path, output_dir: Path) -> None:
    settings = get_settings()
    container = create_services(settings)

    extensions = {".pdf", ".jpg", ".jpeg", ".png"}
    files = [f for f in input_dir.iterdir() if f.suffix.lower() in extensions]

    if not files:
        print(f"No documents found in {input_dir}")
        return

    print(f"Processing {len(files)} documents from {input_dir}...")
    results = []
    for file in files:
        print(f"  Processing: {file.name}", end=" ... ")
        result = await container.processor.process(file, file.name)
        results.append(result)
        print(f"{result.status} (confidence: {result.confidence_score:.1%})")

    # Export batch CSV
    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "batch_results.csv"
    export_batch_to_csv(results, csv_path)
    print(f"\nBatch export saved to: {csv_path}")
    print(f"Processed: {len(results)} documents")


async def main():
    if len(sys.argv) > 1:
        input_dir = Path(sys.argv[1])
    else:
        input_dir = Path(__file__).parent.parent / "sample_docs"

    output_dir = Path(__file__).parent.parent / "exports"
    await batch_process(input_dir, output_dir)


if __name__ == "__main__":
    asyncio.run(main())
