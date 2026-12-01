"""App settings, read from environment variables or a local .env file.

Every URL and model name comes from here, so nothing is hard-coded in the code.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed settings. Env var names are the field names in upper case."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    ollama_url: str = "http://localhost:11434"
    llm_model: str = "qwen2.5:7b"
    embed_model: str = "bge-m3"
    request_timeout: float = 120.0


@lru_cache
def get_settings() -> Settings:
    """Return one shared Settings object (read once, then cached)."""
    return Settings()
