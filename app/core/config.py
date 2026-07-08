"""Application configuration.

Settings are read from environment variables (and from a local .env file
during development). Centralizing them here means the rest of the code never
reads os.environ directly — it just imports `settings`.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Tells pydantic to load values from a .env file if present,
    # and to ignore any env vars we haven't declared here.
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "RAG Service"
    environment: str = "development"

    # Where the database lives. Defaults to a local SQLite file for quick
    # development. In Docker we'll override this with a PostgreSQL URL via the
    # DATABASE_URL environment variable.
    database_url: str = "sqlite:///./dev.db"

    # --- Auth / JWT ---
    # secret_key signs the JWTs. The default is fine for local dev, but MUST be
    # overridden with a long random value in production (via the SECRET_KEY env
    # var). If it leaks, anyone can forge login tokens.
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


# A single shared settings instance imported across the app.
settings = Settings()
