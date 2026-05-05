.DEFAULT_GOAL := help

PYTHON ?= python
COMPOSE ?= docker compose --env-file .env.example
DBT_DIR := dbt

.PHONY: help setup infra-up infra-down generate-data generate-data-medium load-landing validate-files convert-parquet load-raw dbt-debug dbt-run dbt-test airflow-up metrics benchmark reports test clean all

help:
	@echo "Retail Revenue Intelligence Platform"
	@echo ""
	@echo "Recommended local run:"
	@echo "  make all"
	@echo ""
	@echo "Targets:"
	@echo "  setup                 Create local folders and install Python dependencies"
	@echo "  infra-up              Start PostgreSQL and MinIO with Docker Compose"
	@echo "  infra-down            Stop local infrastructure"
	@echo "  generate-data         Generate small synthetic source data"
	@echo "  generate-data-medium  Generate medium synthetic source data"
	@echo "  load-landing          Upload landing files to MinIO when available"
	@echo "  validate-files        Validate source files and write quarantine records"
	@echo "  convert-parquet       Convert landing CSV files to Parquet raw zone"
	@echo "  load-raw              Create schemas and load raw PostgreSQL tables"
	@echo "  dbt-debug             Run dbt debug"
	@echo "  dbt-run               Run dbt models"
	@echo "  dbt-test              Run dbt tests"
	@echo "  airflow-up            Start optional local Airflow services"
	@echo "  metrics               Generate data quality, business, and reconciliation reports"
	@echo "  benchmark             Run query performance benchmark"
	@echo "  reports               Generate all reports"
	@echo "  test                  Run pytest"
	@echo "  clean                 Remove generated local data"

setup:
	$(PYTHON) -m pip install -r requirements.txt
	$(PYTHON) -m src.ingestion.validate_source_files --create-dirs-only

infra-up:
	$(COMPOSE) up -d postgres minio create-minio-bucket

infra-down:
	$(COMPOSE) down

generate-data:
	$(PYTHON) -m src.data_generation.generate_retail_data --scale small

generate-data-medium:
	$(PYTHON) -m src.data_generation.generate_retail_data --scale medium

load-landing:
	$(PYTHON) -m src.ingestion.load_to_landing

validate-files:
	$(PYTHON) -m src.ingestion.validate_source_files

convert-parquet:
	$(PYTHON) -m src.ingestion.convert_to_parquet

load-raw:
	$(PYTHON) -m src.ingestion.load_raw_postgres

dbt-debug:
	cd $(DBT_DIR) && dbt debug --profiles-dir .

dbt-run:
	cd $(DBT_DIR) && dbt run --profiles-dir .

dbt-test:
	cd $(DBT_DIR) && dbt test --profiles-dir .

airflow-up:
	$(COMPOSE) up -d airflow-init airflow-webserver airflow-scheduler

metrics:
	$(PYTHON) -m src.metrics.calculate_quality_metrics
	$(PYTHON) -m src.metrics.calculate_business_metrics
	$(PYTHON) -m src.metrics.calculate_quality_metrics --reconciliation

benchmark:
	$(PYTHON) -m src.metrics.performance_benchmark

reports: metrics benchmark

test:
	pytest

clean:
	$(PYTHON) -m src.ingestion.validate_source_files --clean-generated

all: infra-up generate-data load-landing validate-files convert-parquet load-raw dbt-run dbt-test reports test
