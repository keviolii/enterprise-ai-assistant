"""Application configuration loaded from environment variables."""

from functools import lru_cache

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Central configuration — all values come from environment / .env file."""

    # --- App ---
    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    log_level: str = "INFO"

    # --- Database ---
    database_url: str = "postgresql://assistant_user:assistant_pass@db:5432/enterprise_assistant"

    # --- OpenAI ---
    openai_api_key: str = ""
    llm_model: str = "gpt-4o-mini"
    embedding_model: str = "text-embedding-3-small"

    # --- Security ---
    api_keys: str = ""  # comma-separated
    rate_limit_rpm: int = 60

    # --- RAG Pipeline ---
    chunk_size: int = 1000
    chunk_overlap: int = 200
    top_k_results: int = 5

    # --- Helpers ---
    @property
    def valid_api_keys(self) -> set[str]:
        return {k.strip() for k in self.api_keys.split(",") if k.strip()}

    @property
    def is_testing(self) -> bool:
        return self.app_env == "testing"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
