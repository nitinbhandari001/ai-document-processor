from __future__ import annotations

import shutil
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_BASE = Path(__file__).parent.parent


class Settings(BaseSettings):
    groq_api_key: str = ""
    gemini_api_key: str = ""
    openrouter_api_key: str = ""
    slack_bot_token: str = ""
    slack_channel: str = "#approvals"
    tesseract_cmd: str = ""
    upload_dir: Path = _BASE / "uploads"
    export_dir: Path = _BASE / "exports"
    storage_dir: Path = _BASE / "storage"
    log_level: str = "INFO"
    port: int = 8008

    def is_ocr_available(self) -> bool:
        cmd = self.tesseract_cmd or "tesseract"
        return shutil.which(cmd) is not None

    def has_llm(self) -> bool:
        return bool(self.groq_api_key or self.gemini_api_key or self.openrouter_api_key)

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
