from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone

from src.utils.config import ensure_project_dirs, get_settings
from src.utils.logger import get_logger
from src.utils.minio_client import upload_file

logger = get_logger(__name__)


def convert_to_parquet(upload_to_minio: bool = True) -> dict[str, object]:
    """Convert landing CSV files to raw-zone Parquet files."""
    try:
        import pandas as pd
    except ImportError as exc:  # pragma: no cover - dependency bootstrap path
        raise RuntimeError("pandas and pyarrow are required for Parquet conversion. Run `make setup`.") from exc

    settings = get_settings()
    ensure_project_dirs(settings)
    outputs: list[str] = []
    for csv_path in sorted(settings.landing_dir.glob("*.csv")):
        table_name = csv_path.stem
        parquet_path = settings.raw_dir / f"{table_name}.parquet"
        frame = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
        frame["source_file_name"] = csv_path.name
        frame["pipeline_run_id"] = settings.pipeline_run_id
        frame.to_parquet(parquet_path, index=False)
        outputs.append(str(parquet_path.relative_to(settings.project_root)))
        logger.info("Converted %s to %s", csv_path.name, parquet_path)
        if upload_to_minio:
            try:
                upload_file(parquet_path, f"raw/{parquet_path.name}", settings)
            except Exception as exc:  # noqa: BLE001
                logger.warning("Could not upload raw Parquet %s to MinIO: %s", parquet_path.name, exc)

    manifest = {
        "pipeline_run_id": settings.pipeline_run_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "raw_parquet_files": outputs,
    }
    manifest_path = settings.archive_dir / "raw_parquet_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Convert landing CSV files to raw Parquet.")
    parser.add_argument("--no-minio-upload", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    convert_to_parquet(upload_to_minio=not args.no_minio_upload)


if __name__ == "__main__":
    main()
