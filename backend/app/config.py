from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "ImageUploader"
    api_prefix: str = "/api"
    database_url: str = Field(
        default="postgresql+psycopg://admin:password@localhost:5432/imageuploader"
    )
    db_pool_size: int = Field(default=10)
    db_max_overflow: int = Field(default=20)
    db_pool_timeout: int = Field(default=30)
    db_pool_recycle: int = Field(default=1800)
    openai_api_key: str = Field(default="")
    llm_provider: str = Field(default="openai")
    vision_model: str = Field(default="gpt-4.1-mini")
    gemini_api_key: str = Field(default="")
    gemini_model: str = Field(default="gemini-2.5-flash")
    parse_workers: int = Field(default=4)
    upload_dir: Path = Field(default=Path("C:/temp/testpath"))
    storage_mode: str = Field(default="local")
    max_upload_size_mb: int = Field(default=10)
    cors_origins: list[str] = Field(
        default_factory=lambda: ["http://localhost:5173", "http://127.0.0.1:5173"]
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    return settings
