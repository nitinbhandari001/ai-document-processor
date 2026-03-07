from __future__ import annotations

import asyncio
from datetime import datetime
from typing import Any

import structlog

from ..models import ApprovalAction, DocumentStatus, ProcessingResult

log = structlog.get_logger(__name__)


class ApprovalQueue:
    """In-memory approval queue for human review."""

    def __init__(self) -> None:
        self._queue: dict[str, ProcessingResult] = {}
        self._lock = asyncio.Lock()

    async def submit(self, result: ProcessingResult) -> None:
        async with self._lock:
            updated = result.model_copy(
                update={
                    "status": DocumentStatus.AWAITING_APPROVAL,
                    "updated_at": datetime.utcnow(),
                }
            )
            self._queue[result.document_id] = updated
            log.info("approval_submitted", document_id=result.document_id)

    async def approve(self, document_id: str) -> ProcessingResult:
        async with self._lock:
            result = self._queue.pop(document_id)
            return result.model_copy(
                update={
                    "status": DocumentStatus.APPROVED,
                    "updated_at": datetime.utcnow(),
                }
            )

    async def reject(self, document_id: str, reason: str = "") -> ProcessingResult:
        async with self._lock:
            result = self._queue.pop(document_id)
            return result.model_copy(
                update={
                    "status": DocumentStatus.REJECTED,
                    "error_message": reason,
                    "updated_at": datetime.utcnow(),
                }
            )

    async def edit(self, document_id: str, edits: dict[str, Any]) -> ProcessingResult:
        async with self._lock:
            result = self._queue[document_id]
            new_data = dict(result.extracted_data)
            new_data.update(edits)
            updated = result.model_copy(
                update={
                    "extracted_data": new_data,
                    "updated_at": datetime.utcnow(),
                }
            )
            self._queue[document_id] = updated
            return updated

    async def get(self, document_id: str) -> ProcessingResult | None:
        async with self._lock:
            return self._queue.get(document_id)

    async def list_pending(self) -> list[ProcessingResult]:
        async with self._lock:
            return list(self._queue.values())
