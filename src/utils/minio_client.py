from __future__ import annotations

from pathlib import Path

from src.utils.config import Settings, get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


def _import_minio():
    try:
        from minio import Minio
    except ImportError as exc:  # pragma: no cover - dependency bootstrap path
        raise RuntimeError("minio is required. Run `make setup`.") from exc
    return Minio


def get_client(settings: Settings | None = None):
    settings = settings or get_settings()
    Minio = _import_minio()
    return Minio(
        settings.minio_endpoint,
        access_key=settings.minio_access_key,
        secret_key=settings.minio_secret_key,
        secure=settings.minio_secure,
    )


def ensure_bucket(settings: Settings | None = None) -> None:
    settings = settings or get_settings()
    client = get_client(settings)
    if not client.bucket_exists(settings.minio_bucket):
        client.make_bucket(settings.minio_bucket)
        logger.info("Created MinIO bucket %s", settings.minio_bucket)


def upload_file(local_path: Path, object_name: str, settings: Settings | None = None) -> None:
    settings = settings or get_settings()
    ensure_bucket(settings)
    client = get_client(settings)
    client.fput_object(settings.minio_bucket, object_name, str(local_path))
    logger.info("Uploaded %s to s3://%s/%s", local_path, settings.minio_bucket, object_name)
