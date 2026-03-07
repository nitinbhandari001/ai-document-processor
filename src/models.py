from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


class DocumentType(StrEnum):
    INVOICE = "invoice"
    RECEIPT = "receipt"
    CONTRACT = "contract"
    UNKNOWN = "unknown"


class DocumentStatus(StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    EXTRACTED = "extracted"
    VALIDATED = "validated"
    AWAITING_APPROVAL = "awaiting_approval"
    APPROVED = "approved"
    REJECTED = "rejected"
    ERROR = "error"


class LineItem(BaseModel, frozen=True):
    description: str = ""
    quantity: float = 1.0
    unit_price: float = 0.0
    amount: float = 0.0


class ReceiptItem(BaseModel, frozen=True):
    description: str = ""
    amount: float = 0.0


class ExtractedInvoice(BaseModel, frozen=True):
    invoice_number: str = ""
    invoice_date: str = ""
    due_date: str = ""
    vendor_name: str = ""
    vendor_address: str = ""
    customer_name: str = ""
    customer_address: str = ""
    line_items: list[LineItem] = Field(default_factory=list)
    subtotal: float = 0.0
    tax: float = 0.0
    total: float = 0.0
    currency: str = "USD"
    notes: str = ""


class ExtractedReceipt(BaseModel, frozen=True):
    receipt_number: str = ""
    date: str = ""
    merchant_name: str = ""
    items: list[ReceiptItem] = Field(default_factory=list)
    subtotal: float = 0.0
    tax: float = 0.0
    total: float = 0.0
    payment_method: str = ""


class ExtractedContract(BaseModel, frozen=True):
    contract_title: str = ""
    parties: list[str] = Field(default_factory=list)
    effective_date: str = ""
    expiry_date: str = ""
    value: float = 0.0
    currency: str = "USD"
    terms_summary: str = ""


class ValidationResult(BaseModel, frozen=True):
    is_valid: bool = True
    errors: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class ProcessingResult(BaseModel):
    document_id: str = Field(default_factory=lambda: str(uuid4()))
    filename: str = ""
    document_type: DocumentType = DocumentType.UNKNOWN
    status: DocumentStatus = DocumentStatus.PENDING
    extracted_data: dict[str, Any] = Field(default_factory=dict)
    validation: ValidationResult = Field(default_factory=ValidationResult)
    confidence_score: float = 0.0
    extraction_method: str = "regex"
    processing_time_ms: float = 0.0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    error_message: str = ""


class ApprovalAction(StrEnum):
    APPROVE = "approve"
    REJECT = "reject"
    EDIT = "edit"


class UploadedDocument(BaseModel):
    document_id: str = Field(default_factory=lambda: str(uuid4()))
    filename: str = ""
    file_path: str = ""
    content_type: str = ""
    file_size: int = 0
    uploaded_at: datetime = Field(default_factory=datetime.utcnow)
