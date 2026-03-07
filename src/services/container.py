from __future__ import annotations

from dataclasses import dataclass, field

from ..config import Settings, get_settings
from ..services.ai import AIService
from ..services.slack import SlackService
from ..storage.document_store import DocumentStore
from ..workflow.approval import ApprovalQueue
from ..workflow.processor import DocumentProcessor


@dataclass
class ServiceContainer:
    ai: AIService
    slack: SlackService
    store: DocumentStore
    approval_queue: ApprovalQueue
    processor: DocumentProcessor
    settings: Settings


def create_services(settings: Settings | None = None) -> ServiceContainer:
    if settings is None:
        settings = get_settings()

    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.export_dir.mkdir(parents=True, exist_ok=True)
    settings.storage_dir.mkdir(parents=True, exist_ok=True)

    ai = AIService.from_settings(settings)
    slack = SlackService(token=settings.slack_bot_token, channel=settings.slack_channel)
    store = DocumentStore(settings.storage_dir)
    queue = ApprovalQueue()
    processor = DocumentProcessor(store=store, ai_service=ai)

    return ServiceContainer(
        ai=ai,
        slack=slack,
        store=store,
        approval_queue=queue,
        processor=processor,
        settings=settings,
    )
