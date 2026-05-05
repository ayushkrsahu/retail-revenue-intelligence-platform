# Interview Explanation

## What This Project Does

This project simulates a retail data platform that turns messy revenue-related source data into trusted KPI marts. It focuses on the common analytics problem where gross sales are overstated because cancelled, returned, and failed-payment orders are counted as valid revenue.

## Why Each Tool Was Used

- Python generates data, validates files, loads raw tables, and writes reports.
- MinIO provides a local S3-compatible lake so the design can be explained in cloud terms without creating AWS resources.
- PostgreSQL acts as the local warehouse and audit store.
- dbt structures SQL transformations and tests.
- Airflow orchestrates the pipeline with retries and dependencies.
- Docker Compose makes the local stack reproducible.
- Terraform documents infrastructure as code.
- Ansible automates setup and operational commands.
- Kubernetes manifests show deployment readiness without making Kubernetes mandatory.

## Why The Layers Exist

- Raw preserves source evidence with minimal assumptions.
- Staging standardizes, casts, deduplicates, and filters invalid rows.
- Intermediate applies business logic such as revenue correction and identity resolution.
- Warehouse models durable facts and dimensions.
- Marts answer business questions at reporting grain.

## How dbt Improves Quality

dbt gives each transformation a clear model boundary, supports lineage, and adds tests for uniqueness, nulls, relationships, accepted values, duplicate order items, and revenue logic.

## How Airflow Orchestrates

Airflow runs generation, landing upload, validation, Parquet conversion, raw loading, dbt model builds, tests, metrics, benchmarks, and audit completion as a dependency graph with retries.

## Terraform vs Ansible

Terraform defines infrastructure state, such as containers, networks, volumes, and optional AWS resources. Ansible configures and operates environments, such as installing dependencies, checking health, and running the pipeline.

## Why Kubernetes Was Added

Kubernetes manifests show how ingestion, dbt, and Airflow workloads could be packaged for kind, minikube, or a managed cluster. They are optional because the main project should run locally first.

## Why MinIO/S3-Style Lake

MinIO lets the project demonstrate landing, raw, quarantine, and archive zones using S3-style object storage patterns without needing AWS credentials or cloud spend.

## Why PostgreSQL

PostgreSQL is easy to run locally, supports schemas, indexes, SQL analytics, and dbt-postgres, and is enough to demonstrate warehouse modeling in a portfolio setting.

## Why Snowflake Schema

The snowflake schema separates facts from descriptive dimensions and normalizes product-category-supplier and customer-location relationships. This demonstrates analytical modeling beyond a single flat table.

## Revenue Overstatement Logic

Gross revenue starts from raw order totals. Corrected net revenue excludes cancelled orders, failed-payment orders, and orders without successful payment. Return refunds are subtracted from successful paid orders. The difference is the identified revenue overstatement.

## Data Quality Improvement

The project measures duplicate orders, missing customer IDs, invalid payment statuses, invalid prices and quantities, rejected rows by reason, clean record percentage, and row count reconciliation.

## Query Performance Improvement

The benchmark compares a raw-style query that repeatedly casts and joins detailed records with a pre-aggregated mart query. The mart should be faster because it scans fewer rows and avoids repeated transformation logic.

## Honest Interview Framing

Say: "This is a corporate-style simulated portfolio platform. I built it to demonstrate how I would design a reliable retail revenue reporting pipeline with local infrastructure, dbt tests, audit logging, quarantine, and KPI marts."

Do not say it was used by a real company or that it increased real revenue.
