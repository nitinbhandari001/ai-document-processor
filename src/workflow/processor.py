from __future__ import annotations

import time
from datetime import datetime
from pathlib import Path

import structlog

from ..exceptions import ExtractionError
from ..extraction.detector import detect_file_type, FileType
from ..extraction.pdf_extractor import extract_markdown_from_pdf
from ..extraction.ocr_extractor import extract_text_from_image
from ..extraction.text_cleaner import clean_ocr_text, normalize_text
from ..intelligence.llm_extractor import extract_with_llm
from ..intelligence.regex_extractor import extract_with_regex
from ..intelligence.field_mapper import merge_and_normalize
from ..models import DocumentStatus, DocumentType, ProcessingResult, ValidationResult
from ..storage.document_store import DocumentStore
from ..validation.confidence import compute_confidence
from ..validation.cross_checker import check_line_items_sum
from ..validation.validator import validate_invoice

log = structlog.get_logger(__name__)


class DocumentProcessor:
    def __init__(self, store: DocumentStore, ai_service=None) -> None:
        self._store = store
        self._ai = ai_service

    async def process(self, file_path: Path, filename: str) -> ProcessingResult:
        result = ProcessingResult(filename=filename, status=DocumentStatus.PROCESSING)
        t0 = time.monotonic()

        try:
            # Stage 1: Detect file type
            file_type = detect_file_type(file_path)
            used_ocr = False

            # Stage 2: Extract text
            if file_type in (FileType.DIGITAL_PDF, FileType.SCANNED_PDF):
                raw_text = extract_markdown_from_pdf(file_path)
                raw_text = normalize_text(raw_text)
                if file_type == FileType.SCANNED_PDF:
                    used_ocr = True
            elif file_type == FileType.IMAGE:
                ocr_text = extract_text_from_image(file_path)
                raw_text = clean_ocr_text(ocr_text or "")
                used_ocr = True
            else:
                raw_text = ""

            result = result.model_copy(update={"status": DocumentStatus.EXTRACTED})

            # Stage 3: AI extraction (LLM + regex merge)
            llm_data = None
            extraction_method = "regex"
            if self._ai and raw_text:
                llm_data = await extract_with_llm(raw_text, self._ai)
                if llm_data:
                    extraction_method = "llm"

            regex_data = extract_with_regex(raw_text)
            extracted = merge_and_normalize(llm_data, regex_data)

            # Stage 4: Validate
            validation = validate_invoice(extracted)
            cross_warnings = check_line_items_sum(extracted)
            if cross_warnings:
                validation = validation.model_copy(
                    update={"warnings": list(validation.warnings) + cross_warnings}
                )

            result = result.model_copy(update={"status": DocumentStatus.VALIDATED})

            # Stage 5: Confidence + finalize
            confidence = compute_confidence(extraction_method, validation, used_ocr)
            doc_type = _infer_document_type(extracted)
            elapsed_ms = (time.monotonic() - t0) * 1000

            result = result.model_copy(
                update={
                    "document_type": doc_type,
                    "extracted_data": extracted,
                    "validation": validation,
                    "confidence_score": confidence,
                    "extraction_method": extraction_method,
                    "processing_time_ms": round(elapsed_ms, 1),
                    "status": DocumentStatus.AWAITING_APPROVAL,
                    "updated_at": datetime.utcnow(),
                }
            )

        except Exception as exc:
            log.error("processing_failed", error=str(exc), filename=filename)
            result = result.model_copy(
                update={
                    "status": DocumentStatus.ERROR,
                    "error_message": str(exc),
                    "updated_at": datetime.utcnow(),
                }
            )

        await self._store.save(result)
        return result


def _infer_document_type(data: dict) -> DocumentType:
    if data.get("invoice_number"):
        return DocumentType.INVOICE
    if data.get("merchant_name") or data.get("receipt_number"):
        return DocumentType.RECEIPT
    if data.get("contract_title") or data.get("parties"):
        return DocumentType.CONTRACT
    return DocumentType.UNKNOWN
