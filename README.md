# Retail Revenue Intelligence Platform

## Executive Summary

Retail Revenue Intelligence Platform is a corporate-style simulated data engineering project that builds a trusted retail analytics pipeline from messy source data to KPI-ready marts. It uses a local-first stack with Python, MinIO, PostgreSQL, dbt, Airflow, Docker, Terraform, Ansible, and Kubernetes manifests to demonstrate ingestion, data quality controls, audit logging, warehouse modeling, orchestration, and business-facing reporting without claiming real company impact.

## Business Problem

Retail leadership has unreliable revenue reporting because returned orders, cancelled orders, and failed-payment orders are counted in gross sales. Customer, product, inventory, payment, campaign, and web-event data is messy and disconnected. The business needs trusted KPI marts for revenue, customer value, product performance, payment failures, returns, campaign ROI, and inventory risk.

## Solution Overview

The platform generates reproducible messy retail data, lands it in a local S3-style lake, validates and quarantines bad records, loads text-first raw tables into PostgreSQL, transforms data through dbt raw/staging/intermediate/warehouse/marts layers, and writes Markdown reports for data quality, revenue correction, reconciliation, and query performance.

## Architecture Diagram

```mermaid
flowchart LR
    A[Synthetic retail source data] --> B[Landing zone CSV/JSON]
    B --> C[MinIO S3-compatible data lake]
    B --> D[Validation and quarantine]
    C --> E[Raw Parquet zone]
    B --> F[PostgreSQL raw schema]
    D --> G[Audit rejected_records]
    F --> H[dbt staging]
    H --> I[dbt intermediate business logic]
    I --> J[Warehouse snowflake schema]
    J --> K[Business KPI marts]
    K --> L[Reports and benchmarks]
    M[Airflow DAG] --> A
    M --> B
    M --> F
    M --> H
    M --> L
```

## Tech Stack

| Tool | Purpose |
|---|---|
| Python | Source generation, ingestion, validation, metrics, and report automation |
| pandas and pyarrow | CSV to Parquet conversion for the local data lake raw zone |
| MinIO | Local S3-compatible object storage for landing/raw/quarantine/archive patterns |
| PostgreSQL 16 | Local analytical warehouse and audit store |
| dbt | Tested SQL transformations across staging, intermediate, warehouse, and marts |
| Airflow | Pipeline orchestration with retries, task dependencies, and run IDs |
| Docker Compose | Fast local infrastructure for PostgreSQL, MinIO, dbt, ingestion, and optional Airflow |
| Terraform | Infrastructure as code for local Docker resources and optional AWS extension templates |
| Ansible | Local environment setup, health checks, and repeatable pipeline execution |
| Kubernetes manifests | Optional deployment-ready job/deployment templates for kind or minikube |
| pytest | Regression checks for generation, metrics, db connection, and marts |

## Data Flow

1. `generate_retail_data.py` writes deterministic source files to `data/landing/`.
2. `load_to_landing.py` uploads files to MinIO when available.
3. `validate_source_files.py` validates files and writes rejected records to `data/quarantine/`.
4. `convert_to_parquet.py` writes raw-zone Parquet files to `data/raw/`.
5. `load_raw_postgres.py` loads text-first raw PostgreSQL tables and audit metadata.
6. dbt builds staging, intermediate, warehouse, and marts models.
7. Metrics scripts write Markdown reports to `reports/`.

## Data Lake Design

The local data lake mirrors S3-style lake zones:

- `landing`: original CSV/JSON source extracts
- `raw`: Parquet files with source metadata
- `quarantine`: rejected records with reasons and raw payloads
- `archive`: manifests and generated metric JSON outputs

## PostgreSQL Schema Design

PostgreSQL schemas:

- `raw`: text-first ingestion tables with `source_file_name`, `batch_id`, `pipeline_run_id`, and `loaded_at`
- `staging`: cleaned, typed, deduplicated dbt views
- `intermediate`: business-rule dbt views
- `warehouse`: snowflake schema facts and dimensions
- `marts`: KPI-ready business marts
- `audit`: pipeline runs, manifests, quality results, rejected records, and reconciliation

## dbt Model Structure

```text
staging      -> persisted cleaned tables for trim, standardize, cast, deduplicate, validate
intermediate -> persisted business-rule tables for revenue rules, identity resolution, category standardization
warehouse    -> dimensions and facts using surrogate keys
marts        -> daily revenue, product, customer, campaign, payment, return, inventory, executive KPIs
```

## Snowflake Schema

The warehouse uses fact tables for sales, payments, returns, inventory snapshots, and web events. Dimensions include customer, customer location, product, product category, supplier, date, payment method, campaign, and channel. Product links to category and supplier dimensions, and customer location is separated from customer to demonstrate snowflake normalization.

## Airflow DAG

The `retail_revenue_pipeline` DAG orchestrates generation, landing upload, validation, Parquet conversion, raw load, dbt runs, dbt tests, metric calculation, benchmarking, and audit completion. It uses retries, retry delay, pipeline run IDs, and failure logging.

## Data Quality Strategy

The platform intentionally creates duplicate orders, missing customer IDs, invalid payment statuses, invalid prices, negative quantities, orphan keys, duplicate payments, inventory mismatches, and returns without matching sales. Validation writes bad records to quarantine. dbt staging models then produce typed and deduplicated clean records. dbt tests enforce uniqueness, accepted values, relationships, and revenue logic.

## Audit And Rejected Records

Audit tables track:

- `audit.pipeline_runs`
- `audit.source_file_manifest`
- `audit.data_quality_results`
- `audit.rejected_records`
- `audit.row_count_reconciliation`

Rejected records include table name, file name, record identifier, rejection reason, raw payload, pipeline run ID, and rejection timestamp.

## Business Impact Metrics

Reports calculate:

- Duplicate order percentage before and after cleaning
- Invalid transaction percentage before and after cleaning
- Missing customer ID percentage before and after cleaning
- Rejected record count by reason
- Identified revenue overstatement from returns, cancellations, and failed payments
- Corrected net revenue
- Total processed rows
- Clean record percentage
- Pipeline runtime when audit data is available
- Row count reconciliation across stages

## Performance Benchmark

`performance_benchmark.py` compares a raw-style detailed revenue query with a pre-aggregated mart query. The benchmark explains why marts are faster: less casting, fewer joins, smaller scan volume, and reporting-grain aggregation.

## How To Run Locally

```bash
cd retail-revenue-intelligence-platform
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
make infra-up
make all
```

Open MinIO console at `http://localhost:9001` and PostgreSQL at `localhost:5432`.

Airflow is installed in the Airflow Docker image via `requirements-airflow.txt`; it is intentionally not required in the host virtual environment for the small local pipeline.

Airflow UI defaults to `http://localhost:8081` in `.env.example` because many Windows machines already have another service on `8080`.

### Windows Fallback Without Make

If GNU Make is not installed, or if another local PostgreSQL already uses `5432`, run the same local pipeline directly:

```powershell
$env:POSTGRES_PORT="55432"
docker compose --env-file .env.example up -d postgres minio create-minio-bucket
.\.venv\Scripts\python.exe -m src.data_generation.generate_retail_data --scale small
.\.venv\Scripts\python.exe -m src.ingestion.load_to_landing
.\.venv\Scripts\python.exe -m src.ingestion.validate_source_files
.\.venv\Scripts\python.exe -m src.ingestion.convert_to_parquet
.\.venv\Scripts\python.exe -m src.ingestion.load_raw_postgres
.\.venv\Scripts\dbt.exe run --profiles-dir dbt --project-dir dbt --threads 1
.\.venv\Scripts\dbt.exe test --profiles-dir dbt --project-dir dbt --threads 1
.\.venv\Scripts\python.exe -m src.metrics.calculate_quality_metrics
.\.venv\Scripts\python.exe -m src.metrics.calculate_quality_metrics --reconciliation
.\.venv\Scripts\python.exe -m src.metrics.calculate_business_metrics
.\.venv\Scripts\python.exe -m src.metrics.performance_benchmark
.\.venv\Scripts\pytest.exe
```

## Docker And Terraform

Fast path:

```bash
make infra-up
make all
```

Optional local Terraform:

```bash
cd infra/terraform/local
terraform init
terraform plan
terraform apply
```

The AWS Terraform folder is a template only. Do not run `terraform apply` there unless you explicitly intend to create AWS resources.

## How Ansible Fits

Ansible automates local setup, health checks, and pipeline execution:

```bash
ansible-playbook -i infra/ansible/inventory.ini infra/ansible/playbooks/setup_local.yml
ansible-playbook -i infra/ansible/inventory.ini infra/ansible/playbooks/health_check.yml
ansible-playbook -i infra/ansible/inventory.ini infra/ansible/playbooks/run_pipeline.yml
```

Terraform defines infrastructure. Ansible configures and runs operational workflows.

## Kubernetes Notes

Kubernetes manifests are optional and intended for kind or minikube later. They include a namespace, configmap, secrets template, ingestion job, dbt runner job, and Airflow placeholder. The first local run does not require Kubernetes.

## AWS Extension Plan

The AWS extension maps MinIO zones to S3 buckets, PostgreSQL to RDS or Redshift, Docker jobs to ECS/EKS, and local secrets to AWS Secrets Manager. The template includes least-privilege IAM comments and no hardcoded AWS secrets.

## Screenshots

Add screenshots after running locally:

- Airflow DAG graph
- dbt lineage graph
- MinIO bucket zones
- PostgreSQL warehouse tables
- Markdown metric reports

## CV Bullets

See `reports/cv_bullets.md` for honest, interview-safe resume bullets.

## Interview Talking Points

Use this project to explain:

- Why raw, staging, intermediate, warehouse, and marts layers exist
- How revenue overstatement is identified
- How rejected-record quarantine improves trust
- How dbt tests enforce transformation quality
- How Airflow coordinates reliable reruns
- How Terraform and Ansible serve different platform roles
- Why local MinIO is a good S3-style development stand-in

## Future Improvements

- Add dbt snapshots for slowly changing dimensions
- Add Great Expectations or Soda for expanded quality checks
- Add Superset or Metabase dashboards
- Add CI with Docker Compose service containers
- Add incremental dbt models for medium and large data scales
- Add object storage partitioning by date and pipeline run ID
