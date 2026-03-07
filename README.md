# AI Document Processor

Intelligent document processor: upload PDF/image → AI extracts structured data → validates → human approval → export to JSON/CSV.

**Port:** 8008 | **Works fully without LLM keys or Tesseract** (regex fallback)

## Features

- PDF (digital + scanned) and image (JPG/PNG) ingestion
- LLM cascade: Groq → Gemini → OpenRouter → regex fallback
- Field extraction: invoice #, dates, vendor, line items, totals
- Cross-validation: line items sum ≈ subtotal, subtotal+tax ≈ total
- Human approval queue with edit/approve/reject
- Export to JSON or CSV (single + batch)
- Slack notifications (optional)
- 29 tests, all pass without API keys or Tesseract

## Quick Start

```bash
cd C:\Users\Nitin\portfolio\ai-document-processor
py -m venv .venv && .venv\Scripts\activate
pip install -e ".[dev]"

# Generate sample docs
py scripts/generate_sample_docs.py

# Run demo (processes all sample docs)
py scripts/demo.py

# Run tests
pytest tests/ -v

# Start API server
uvicorn src.app:app --port 8008
# Swagger UI: http://localhost:8008/docs
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/upload` | Upload single document |
| POST | `/upload-batch` | Upload multiple documents |
| GET | `/documents` | List all documents |
| GET | `/documents/{id}` | Get document details |
| POST | `/documents/{id}/approve` | Approve document |
| POST | `/documents/{id}/reject` | Reject document |
| PATCH | `/documents/{id}/edit` | Edit extracted fields |
| POST | `/documents/{id}/reprocess` | Reprocess document |
| GET | `/documents/{id}/export` | Export single (json/csv) |
| GET | `/export/batch` | Export all (json/csv) |
| GET | `/stats` | Processing statistics |
| GET | `/health` | Health check |

## Configuration (.env)

```
GROQ_API_KEY=        # optional — enables LLM extraction
GEMINI_API_KEY=      # optional — LLM fallback
OPENROUTER_API_KEY=  # optional — LLM fallback
SLACK_BOT_TOKEN=     # optional — approval notifications
SLACK_CHANNEL=#approvals
TESSERACT_CMD=       # optional — auto-detected
```

## Architecture

```
Upload → Detect (magic bytes) → Extract text (pdfplumber/OCR)
       → AI Extract (LLM cascade) + Regex → Merge & Normalize
       → Validate (fields + cross-check) → Confidence score
       → Approval queue → Export
```

## Scripts

- `py scripts/generate_sample_docs.py` — create test PDFs/images
- `py scripts/demo.py` — process all samples, export results
- `py scripts/demo_single.py [file]` — process one file, step-by-step
- `py scripts/batch_process.py [dir]` — batch process a directory
