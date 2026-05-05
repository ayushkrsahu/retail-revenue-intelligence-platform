# AWS Extension Plan

The AWS folder is an optional extension template. It is not required for the local portfolio version and should not be applied without explicit approval.

## Local To AWS Mapping

| Local component | AWS extension |
|---|---|
| MinIO landing/raw/quarantine/archive | S3 buckets or prefixes |
| PostgreSQL | RDS PostgreSQL or Redshift |
| Docker Compose services | ECS tasks or EKS workloads |
| Airflow local container | MWAA, ECS-hosted Airflow, or EKS Airflow |
| `.env` local config | AWS Secrets Manager and SSM Parameter Store |
| Local Parquet files | S3 Parquet lake partitions |

## Security Notes

- Do not hardcode AWS secrets.
- Use IAM roles for compute.
- Scope S3 permissions by bucket and prefix.
- Store database passwords in Secrets Manager.
- Use private subnets for RDS.
- Enable encryption and versioning on data lake buckets.

## Suggested Migration Steps

1. Replace MinIO helper settings with S3 endpoints.
2. Deploy S3 buckets for lake zones.
3. Move PostgreSQL to RDS or warehouse tables to Redshift.
4. Run dbt from CI, ECS, or EKS.
5. Run Airflow from MWAA or managed Kubernetes.
6. Add cloud monitoring and alerting.
