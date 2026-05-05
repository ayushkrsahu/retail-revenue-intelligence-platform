from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone

from src.utils.config import ensure_project_dirs, get_settings
from src.utils.logger import get_logger
from src.utils.minio_client import upload_file

logger = get_logger(__name__)


def upload_landing_files() -> dict[str, object]:
    settings = get_settings()
    ensure_project_dirs(settings)
    uploaded: list[str] = []
    skipped: list[str] = []
    for path in sorted(settings.landing_dir.glob("*")):
        if not path.is_file() or path.name == ".gitkeep":
            continue
        object_name = f"landing/{path.name}"
        try:
            upload_file(path, object_name, settings)
            uploaded.append(object_name)
        except Exception as exc:  # noqa: BLE001 - MinIO may not be running in local bootstrap
            logger.warning("Could not upload %s to MinIO: %s", path.name, exc)
            skipped.append(path.name)

    manifest = {
        "pipeline_run_id": settings.pipeline_run_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "uploaded": uploaded,
        "skipped": skipped,
        "note": "Skipped files remain available in the local landing zone.",
    }
    manifest_path = settings.archive_dir / "landing_upload_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    logger.info("Landing upload manifest written to %s", manifest_path)
    return manifest


def main() -> None:
    argparse.ArgumentParser(description="Upload local landing files to MinIO.").parse_args()
    upload_landing_files()


if __name__ == "__main__":
    main()
