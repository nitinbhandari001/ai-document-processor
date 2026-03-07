from __future__ import annotations

import shutil
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import structlog
from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from .config import Settings, get_settings
from .models import ApprovalAction, DocumentStatus, ProcessingResult
from .services.container import ServiceContainer, create_services
from .workflow.exporter import export_batch_to_csv, export_to_json

log = structlog.get_logger(__name__)

_container: ServiceContainer | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _container
    _container = create_services()
    log.info("service_started", port=_container.settings.port)
    yield
    _container = None


app = FastAPI(
    title="AI Document Processor",
    description="Upload PDF/image → AI extracts structured data → human approval → export",
    version="0.1.0",
    lifespan=lifespan,
)


def get_container() -> ServiceContainer:
    if _container is None:
        raise RuntimeError("Services not initialized")
    return _container


# ── Health ──────────────────────────────────────────────────────────────────

@app.get("/health")
async def health():
    c = get_container()
    return {
        "status": "ok",
        "ocr_available": c.settings.is_ocr_available(),
        "llm_available": c.settings.has_llm(),
        "slack_configured": c.slack.is_configured,
    }


# ── Stats ────────────────────────────────────────────────────────────────────

@app.get("/stats")
async def stats():
    c = get_container()
    docs = await c.store.list_all()
    pending = await c.approval_queue.list_pending()
    by_status: dict[str, int] = {}
    by_type: dict[str, int] = {}
    for d in docs:
        by_status[d.status] = by_status.get(d.status, 0) + 1
        by_type[d.document_type] = by_type.get(d.document_type, 0) + 1
    return {
        "total_documents": len(docs),
        "pending_approval": len(pending),
        "by_status": by_status,
        "by_type": by_type,
    }


# ── Upload ───────────────────────────────────────────────────────────────────

@app.post("/upload", response_model=ProcessingResult)
async def upload_document(file: UploadFile = File(...)):
    c = get_container()
    ext = Path(file.filename or "upload").suffix
    saved = c.settings.upload_dir / f"{uuid.uuid4()}{ext}"
    saved.parent.mkdir(parents=True, exist_ok=True)
    with open(saved, "wb") as f:
        shutil.copyfileobj(file.file, f)
    result = await c.processor.process(saved, file.filename or saved.name)
    if result.status == DocumentStatus.AWAITING_APPROVAL:
        await c.approval_queue.submit(result)
        await c.slack.notify_approval_needed(
            result.document_id, result.filename, result.confidence_score
        )
    return result


@app.post("/upload-batch")
async def upload_batch(files: list[UploadFile] = File(...)):
    c = get_container()
    results = []
    for file in files:
        ext = Path(file.filename or "upload").suffix
        saved = c.settings.upload_dir / f"{uuid.uuid4()}{ext}"
        saved.parent.mkdir(parents=True, exist_ok=True)
        with open(saved, "wb") as f:
            shutil.copyfileobj(file.file, f)
        result = await c.processor.process(saved, file.filename or saved.name)
        if result.status == DocumentStatus.AWAITING_APPROVAL:
            await c.approval_queue.submit(result)
        results.append(result)
    return {"processed": len(results), "results": results}


# ── Documents ────────────────────────────────────────────────────────────────

@app.get("/documents", response_model=list[ProcessingResult])
async def list_documents():
    c = get_container()
    return await c.store.list_all()


@app.get("/documents/{document_id}", response_model=ProcessingResult)
async def get_document(document_id: str):
    c = get_container()
    try:
        return await c.store.get(document_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Document not found")


@app.post("/documents/{document_id}/reprocess", response_model=ProcessingResult)
async def reprocess_document(document_id: str):
    c = get_container()
    try:
        doc = await c.store.get(document_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Document not found")
    # Find the uploaded file
    upload_files = list(c.settings.upload_dir.glob("*"))
    # Re-process by filename match
    matching = [f for f in upload_files if f.stem and doc.filename and doc.filename in f.name]
    if not matching:
        raise HTTPException(status_code=400, detail="Original file not found for reprocessing")
    result = await c.processor.process(matching[0], doc.filename)
    if result.status == DocumentStatus.AWAITING_APPROVAL:
        await c.approval_queue.submit(result)
    return result


# ── Approval ─────────────────────────────────────────────────────────────────

@app.post("/documents/{document_id}/approve", response_model=ProcessingResult)
async def approve_document(document_id: str):
    c = get_container()
    pending = await c.approval_queue.get(document_id)
    if not pending:
        raise HTTPException(status_code=404, detail="Document not in approval queue")
    result = await c.approval_queue.approve(document_id)
    await c.store.save(result)
    return result


@app.post("/documents/{document_id}/reject", response_model=ProcessingResult)
async def reject_document(document_id: str, reason: str = ""):
    c = get_container()
    pending = await c.approval_queue.get(document_id)
    if not pending:
        raise HTTPException(status_code=404, detail="Document not in approval queue")
    result = await c.approval_queue.reject(document_id, reason)
    await c.store.save(result)
    return result


@app.patch("/documents/{document_id}/edit", response_model=ProcessingResult)
async def edit_document(document_id: str, edits: dict[str, Any]):
    c = get_container()
    pending = await c.approval_queue.get(document_id)
    if not pending:
        raise HTTPException(status_code=404, detail="Document not in approval queue")
    result = await c.approval_queue.edit(document_id, edits)
    await c.store.save(result)
    return result


# ── Export ────────────────────────────────────────────────────────────────────

@app.get("/documents/{document_id}/export")
async def export_document(document_id: str, format: str = "json"):
    c = get_container()
    try:
        result = await c.store.get(document_id)
    except Exception:
        raise HTTPException(status_code=404, detail="Document not found")

    out_dir = c.settings.export_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    if format == "csv":
        out_path = out_dir / f"{document_id}.csv"
        from .workflow.exporter import export_to_csv
        export_to_csv(result, out_path)
        return FileResponse(str(out_path), media_type="text/csv", filename=f"{document_id}.csv")
    else:
        out_path = out_dir / f"{document_id}.json"
        export_to_json(result, out_path)
        return FileResponse(str(out_path), media_type="application/json", filename=f"{document_id}.json")


@app.get("/export/batch")
async def batch_export(format: str = "csv"):
    c = get_container()
    docs = await c.store.list_all()
    if not docs:
        raise HTTPException(status_code=404, detail="No documents to export")

    out_dir = c.settings.export_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    if format == "csv":
        out_path = out_dir / "batch_export.csv"
        export_batch_to_csv(docs, out_path)
        return FileResponse(str(out_path), media_type="text/csv", filename="batch_export.csv")
    else:
        out_path = out_dir / "batch_export.json"
        data = [d.model_dump(mode="json") for d in docs]
        import json
        out_path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
        return FileResponse(str(out_path), media_type="application/json", filename="batch_export.json")
