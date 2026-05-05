# Local Terraform

This Terraform module provisions local Docker infrastructure for the portfolio platform:

- PostgreSQL 16 container
- MinIO container
- Docker network
- Persistent Docker volumes

It is optional because `docker-compose.yml` is the fastest local path.

```bash
cd infra/terraform/local
terraform init
terraform plan -var="minio_access_key=<local-access-key>" -var="minio_secret_key=<local-secret-key>"
terraform apply -var="minio_access_key=<local-access-key>" -var="minio_secret_key=<local-secret-key>"
```

Local PostgreSQL defaults are intentionally demo-safe. MinIO credentials are supplied as variables so placeholder secrets do not live outside `.env.example`.
