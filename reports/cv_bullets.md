# CV Bullets

- Built a corporate-style retail data engineering platform using Terraform, Ansible, Airflow, dbt, Docker, Kubernetes manifests, PostgreSQL, and S3-compatible object storage to process sales, payment, return, inventory, campaign, customer, and web-event datasets.
- Designed a snowflake-schema analytics warehouse with fact and dimension tables supporting revenue, customer, product, payment, return, campaign, and inventory reporting.
- Implemented dbt transformations and tests across staging, intermediate, warehouse, and marts layers, improving data quality and creating trusted KPI-ready datasets.
- Automated the full pipeline with Airflow, including ingestion, validation, transformation, testing, metric calculation, reporting, retries, and audit logging.
- Identified revenue reporting overstatement caused by returned, cancelled, and failed-payment orders, and produced corrected net revenue marts for executive reporting.
- Improved analytical query performance by comparing detailed fact-table queries against pre-aggregated mart queries.
