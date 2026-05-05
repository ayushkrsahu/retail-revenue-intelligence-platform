from pathlib import Path

from src.data_generation.generate_retail_data import generate_retail_data
from src.ingestion.validate_source_files import REQUIRED_COLUMNS


def test_data_generation_creates_required_files(tmp_path: Path) -> None:
    landing_dir = tmp_path / "landing"
    counts = generate_retail_data(scale="small", output_dir=landing_dir, seed=123, orders_override=50)

    for table_name in REQUIRED_COLUMNS:
        path = landing_dir / f"{table_name}.csv"
        assert path.exists(), f"Missing generated file: {path}"
        assert path.stat().st_size > 0
        assert table_name in counts
