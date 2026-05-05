from pathlib import Path

from src.data_generation.generate_retail_data import generate_retail_data
from src.ingestion.validate_source_files import validate_source_files
from src.metrics.calculate_business_metrics import calculate_business_metrics
from src.metrics.calculate_quality_metrics import calculate_quality_metrics


def test_metrics_scripts_generate_reports(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("DATA_DIR", str(tmp_path))
    generate_retail_data(scale="small", output_dir=tmp_path / "landing", seed=456, orders_override=100)
    validate_source_files(pipeline_run_id="pytest-metrics")

    quality = calculate_quality_metrics()
    business = calculate_business_metrics()

    project_reports = Path(__file__).resolve().parents[1] / "reports"
    assert (project_reports / "data_quality_report.md").exists()
    assert (project_reports / "business_impact_report.md").exists()
    assert quality["total_processed_rows"] > 0
    assert business["gross_revenue"] >= business["corrected_net_revenue"]
