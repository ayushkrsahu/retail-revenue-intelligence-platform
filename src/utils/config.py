from __future__ import annotations

import os
import uuid
from dataclasses import dataclass, field
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - optional until dependencies are installed
    load_dotenv = None


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _load_env() -> None:
    if load_dotenv:
        env_path = PROJECT_ROOT / ".env"
        example_path = PROJECT_ROOT / ".env.example"
        load_dotenv(env_path if env_path.exists() else example_path)


_load_env()


@dataclass(frozen=True)
class Settings:
    project_root: Path = PROJECT_ROOT
    environment: str = field(default_factory=lambda: os.getenv("ENVIRONMENT", "local"))
    data_dir: Path = field(default_factory=lambda: PROJECT_ROOT / os.getenv("DATA_DIR", "data"))
    pipeline_run_id: str = field(default_factory=lambda: os.getenv("PIPELINE_RUN_ID", f"manual-{uuid.uuid4()}"))

    postgres_host: str = field(default_factory=lambda: os.getenv("POSTGRES_HOST", "localhost"))
    postgres_port: int = field(default_factory=lambda: int(os.getenv("POSTGRES_PORT", "5432")))
    postgres_db: str = field(default_factory=lambda: os.getenv("POSTGRES_DB", "retail_dw"))
    postgres_user: str = field(default_factory=lambda: os.getenv("POSTGRES_USER", "retail_user"))
    postgres_password: str = field(default_factory=lambda: os.getenv("POSTGRES_PASSWORD", "retail_password"))

    minio_endpoint: str = field(default_factory=lambda: os.getenv("MINIO_ENDPOINT", "localhost:9000"))
    minio_access_key: str = field(default_factory=lambda: os.getenv("MINIO_ACCESS_KEY", "minioadmin"))
    minio_secret_key: str = field(default_factory=lambda: os.getenv("MINIO_SECRET_KEY", "minioadmin123"))
    minio_secure: bool = field(default_factory=lambda: os.getenv("MINIO_SECURE", "false").lower() == "true")
    minio_bucket: str = field(default_factory=lambda: os.getenv("MINIO_BUCKET", "retail-data-lake"))

    @property
    def landing_dir(self) -> Path:
        return self.data_dir / "landing"

    @property
    def raw_dir(self) -> Path:
        return self.data_dir / "raw"

    @property
    def quarantine_dir(self) -> Path:
        return self.data_dir / "quarantine"

    @property
    def archive_dir(self) -> Path:
        return self.data_dir / "archive"

    @property
    def reports_dir(self) -> Path:
        return self.project_root / "reports"

    @property
    def db_url(self) -> str:
        return (
            f"postgresql+psycopg2://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def psycopg2_dsn(self) -> dict[str, object]:
        return {
            "host": self.postgres_host,
            "port": self.postgres_port,
            "dbname": self.postgres_db,
            "user": self.postgres_user,
            "password": self.postgres_password,
        }


def get_settings() -> Settings:
    return Settings()


def ensure_project_dirs(settings: Settings | None = None) -> None:
    settings = settings or get_settings()
    for path in [
        settings.landing_dir,
        settings.raw_dir,
        settings.quarantine_dir,
        settings.archive_dir,
        settings.reports_dir,
    ]:
        path.mkdir(parents=True, exist_ok=True)
