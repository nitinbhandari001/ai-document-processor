from __future__ import annotations

import structlog

log = structlog.get_logger(__name__)


class SlackService:
    def __init__(self, token: str, channel: str) -> None:
        self._token = token
        self._channel = channel
        self._client = None
        if token:
            try:
                from slack_sdk.web.async_client import AsyncWebClient
                self._client = AsyncWebClient(token=token)
            except Exception:
                pass

    @property
    def is_configured(self) -> bool:
        return bool(self._token and self._client)

    async def notify_approval_needed(self, document_id: str, filename: str, confidence: float) -> None:
        if not self.is_configured:
            log.info("slack_not_configured_skip_notify", document_id=document_id)
            return
        try:
            text = (
                f":page_facing_up: Document ready for approval\n"
                f"*File:* {filename}\n"
                f"*ID:* `{document_id}`\n"
                f"*Confidence:* {confidence:.0%}"
            )
            await self._client.chat_postMessage(channel=self._channel, text=text)
        except Exception as exc:
            log.warning("slack_notify_failed", error=str(exc))
