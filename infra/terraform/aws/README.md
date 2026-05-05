# AWS Terraform Extension

This folder is an optional extension template. It is not required for the local portfolio run and should not be applied without explicit approval.

It includes placeholders for:

- S3 buckets for landing, raw, quarantine, and archive zones
- IAM role and least-privilege S3 policy template
- Optional RDS PostgreSQL placeholder
- Variables for project name, region, environment, and bucket suffix

Safe workflow:

```bash
cd infra/terraform/aws
terraform init
terraform plan -var="bucket_suffix=<globally-unique-suffix>"
```

Do not run `terraform apply` unless you intentionally want to create AWS resources.
