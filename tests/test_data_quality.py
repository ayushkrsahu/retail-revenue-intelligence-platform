from pathlib import Path

from src.data_generation.generate_retail_data import generate_retail_data
from src.ingestion.validate_source_files import validate_source_files


def test_validation_writes_rejected_records(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    generate_retail_data(scale="small", output_dir=tmp_path / "landing", seed=123, orders_override=100)

    summary = validate_source_files(pipeline_run_id="pytest-run")
    rejected_path = tmp_path / "quarantine" / "rejected_records.csv"

    assert rejected_path.exists()
    assert summary["total_rejected_rows"] >= 0
    assert "orders" in summary["tables"]
