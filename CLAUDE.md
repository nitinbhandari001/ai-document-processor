# CLAUDE.md — AI Document Processor

## Key Facts

- Python 3.12, `py` command, FastAPI port 8008
- Run: `uvicorn src.app:app --port 8008`
- Tests: `pytest tests/ -v` (29 tests, all pass without API keys or Tesseract)
- Sample docs: `py scripts/generate_sample_docs.py`
- Demo: `py scripts/demo.py`

## Architecture

- `src/config.py` — pydantic-settings, `is_ocr_available()`, `has_llm()`
- `src/models.py` — DocumentType, DocumentStatus, LineItem, ProcessingResult, etc.
- `src/extraction/` — detector, pdf_extractor, ocr_extractor, image_preprocessor, text_cleaner
- `src/intelligence/` — llm_extractor, regex_extractor, field_mapper
- `src/validation/` — validator, cross_checker, confidence
- `src/workflow/` — approval (in-memory queue), exporter (JSON/CSV), processor (pipeline)
- `src/storage/` — document_store (in-memory dict + JSON persist)
- `src/services/` — ai (LLM cascade), slack (optional), container (ServiceContainer)
- `src/app.py` — FastAPI, 12 endpoints

## Patterns

- LLM cascade: Groq → Gemini → OpenRouter (all optional, regex fallback always works)
- Tesseract optional: `shutil.which("tesseract")` check, returns None if unavailable
- line_items: `list[dict]` with keys: description, quantity, unit_price, amount
- Batch CSV: one row per doc, line_items JSON-serialized in column
- `reportlab` for PDF generation (pure Python, no GTK3)

## Known Gotchas

- `datetime.utcnow()` deprecation warnings are benign (Python 3.12)
- OCR tests skip automatically if Tesseract not installed
- `pymupdf4llm` fallback to pdfplumber if import fails
