# Architecture

The Retail Revenue Intelligence Platform is a local-first data engineering platform that simulates a corporate retail revenue reporting environment. It is designed to be runnable without AWS while preserving cloud-style design patterns.

```mermaid
flowchart TD
    subgraph Source
        A[Customers]
        B[Orders]
        C[Payments]
        D[Returns]
        E[Products]
        F[Inventory]
        G[Campaigns]
        H[Web Events]
    end

    Source --> I[Landing Zone]
    I --> J[Validation]
    J --> K[Quarantine]
    I --> L[Raw Parquet Zone]
    I --> M[PostgreSQL Raw Text Tables]
    M --> N[dbt Staging]
    N --> O[dbt Intermediate]
    O --> P[Warehouse Snowflake Schema]
    P --> Q[KPI Marts]
    Q --> R[Markdown Reports]
    K --> S[Audit Schema]
    M --> S
```

## Local Components

- Docker Compose starts PostgreSQL and MinIO.
- Python modules generate, validate, ingest, and report data.
- dbt handles SQL transformations and tests.
- Airflow orchestrates the full pipeline run.
- Terraform and Ansible document platform automation patterns.
- Kubernetes manifests provide optional deployment templates.

## Why Local First

Local-first development keeps the project reproducible and safe. It avoids accidental cloud spend, hardcoded secrets, and hidden managed-service dependencies while preserving an S3-style lake and warehouse workflow.
