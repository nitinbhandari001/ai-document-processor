"""Process a single document step-by-step with detailed output."""
from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config import get_settings
from src.extraction.detector import detect_file_type
from src.extraction.pdf_extractor import extract_markdown_from_pdf
from src.extraction.text_cleaner import normalize_text
from src.intelligence.regex_extractor import extract_with_regex
from src.intelligence.field_mapper import merge_and_normalize
from src.models import ValidationResult
from src.validation.validator import validate_invoice
from src.validation.cross_checker import check_line_items_sum
from src.validation.confidence import compute_confidence


async def process_single(file_path: Path) -> None:
    print(f"\n{'='*60}")
    print(f"Processing: {file_path.name}")
    print(f"{'='*60}")

    # Step 1: Detect
    file_type = detect_file_type(file_path)
    print(f"\n[1] File type: {file_type}")

    # Step 2: Extract text
    suffix = file_path.suffix.lower()
    if suffix == ".pdf":
        text = extract_markdown_from_pdf(file_path)
        text = normalize_text(text)
    else:
        print("  (Image — OCR not available, skipping)")
        text = ""

    print(f"[2] Extracted text ({len(text)} chars):")
    print(f"    {text[:200]}..." if len(text) > 200 else f"    {text}")

    # Step 3: Regex extraction
    regex_data = extract_with_regex(text)
    merged = merge_and_normalize(None, regex_data)
    print(f"\n[3] Regex extracted fields: {list(merged.keys())}")

    # Step 4: Validate
    validation = validate_invoice(merged)
    cross_warnings = check_line_items_sum(merged)
    print(f"\n[4] Validation: valid={validation.is_valid}")
    if validation.errors:
        print(f"    Errors: {validation.errors}")
    if cross_warnings:
        print(f"    Cross-check warnings: {cross_warnings}")

    # Step 5: Confidence
    confidence = compute_confidence("regex", validation)
    print(f"\n[5] Confidence score: {confidence:.1%}")

    # Summary
    print(f"\n[Result]")
    print(json.dumps(merged, indent=2, default=str))


async def main():
    sample_dir = Path(__file__).parent.parent / "sample_docs"
    if len(sys.argv) > 1:
        target = Path(sys.argv[1])
    else:
        pdfs = list(sample_dir.glob("*.pdf"))
        if not pdfs:
            print("No sample docs found. Run: py scripts/generate_sample_docs.py")
            return
        target = pdfs[0]

    await process_single(target)


if __name__ == "__main__":
    asyncio.run(main())
