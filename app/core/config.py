"""Application configuration.

Settings are read from environment variables (and from a local .env file
during development). Centralizing them here means the rest of the code never
reads os.environ directly — it just imports `settings`.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "RAG Service"
    environment: str = "development"

    # Where the database lives. Defaults to a local SQLite file for quick
    # development. In Docker we'll override this with a PostgreSQL URL via the
    # DATABASE_URL environment variable.
    database_url: str = "sqlite:///./dev.db"

    # --- Auth / JWT ---
    secret_key: str = "dev-secret-change-me-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    # Where uploaded PDF files are stored on disk (per-user subfolders).
    storage_dir: str = "./storage/uploads"

    # --- Redis (caching + rate limiting) ---
    redis_url: str = "redis://localhost:6379/0"
    cache_ttl_seconds: int = 3600  # cached answers live for 1 hour
    rate_limit_max_requests: int = 30  # allowed queries per window, per user
    rate_limit_window_seconds: int = 60

    # --- RAG engine ---
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str = ""  # empty -> treated as no key (local Qdrant)
    qdrant_collection: str = "researchpaper_qa"
    groq_api_key: str = ""
    llm_model: str = "llama-3.3-70b-versatile"
    embedding_model: str = "all-MiniLM-L6-v2"


settings = Settings()
