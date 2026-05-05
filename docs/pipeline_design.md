# Pipeline Design

The pipeline is organized around reproducibility, idempotency, and observability.

## Stages

1. Generate deterministic synthetic source data.
2. Upload source files to MinIO landing when available.
3. Validate files and write rejected records.
4. Convert source files to Parquet raw zone.
5. Load text-first raw PostgreSQL tables.
6. Run dbt staging models.
7. Run dbt intermediate business logic.
8. Build warehouse facts and dimensions.
9. Build business marts.
10. Run dbt tests.
11. Generate quality, business, reconciliation, and performance reports.

## Idempotency

Each run receives a `pipeline_run_id`. Raw loading deletes and reloads records for that run ID. dbt models are rebuilt as views or tables, so reruns converge to the same output for the same source files.

## Batch IDs

Raw records include a `batch_id` built from the pipeline run ID and table name. This supports file-level tracing and row count reconciliation.

## Airflow Flow

```mermaid
flowchart LR
    A[start_pipeline_run] --> B[generate_data]
    B --> C[upload_to_landing]
    C --> D[validate_source_files]
    D --> E[convert_to_parquet]
    E --> F[load_raw_postgres]
    F --> G[run_dbt_staging]
    G --> H[run_dbt_intermediate]
    H --> I[run_dbt_warehouse]
    I --> J[run_dbt_marts]
    J --> K[run_dbt_tests]
    K --> L[calculate_quality_metrics]
    L --> M[calculate_business_metrics]
    M --> N[run_performance_benchmark]
    N --> O[generate_reports]
    O --> P[end_pipeline_run]
```
