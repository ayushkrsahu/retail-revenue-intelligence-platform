terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = var.project_name
      Environment = var.environment
      ManagedBy   = "terraform"
      Purpose     = "portfolio-extension-template"
    }
  }
}

locals {
  zones = toset(["landing", "raw", "quarantine", "archive"])
}

resource "aws_s3_bucket" "lake_zone" {
  for_each = local.zones
  bucket   = "${var.project_name}-${var.environment}-${each.key}-${var.bucket_suffix}"
}

resource "aws_s3_bucket_versioning" "lake_zone" {
  for_each = aws_s3_bucket.lake_zone
  bucket   = each.value.id

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "lake_zone" {
  for_each = aws_s3_bucket.lake_zone
  bucket   = each.value.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

# Placeholder role for future ingestion/orchestration compute.
# In a real deployment, scope actions to the exact buckets, prefixes, and AWS services used.
resource "aws_iam_role" "pipeline_role" {
  name = "${var.project_name}-${var.environment}-pipeline-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          Service = "ecs-tasks.amazonaws.com"
        }
        Action = "sts:AssumeRole"
      }
    ]
  })
}

resource "aws_iam_policy" "lake_access" {
  name        = "${var.project_name}-${var.environment}-lake-access"
  description = "Least-privilege template for S3-style data lake access."

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:DeleteObject"
        ]
        Resource = [
          for bucket in aws_s3_bucket.lake_zone : "${bucket.arn}/*"
        ]
      },
      {
        Effect = "Allow"
        Action = ["s3:ListBucket"]
        Resource = [
          for bucket in aws_s3_bucket.lake_zone : bucket.arn
        ]
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "lake_access" {
  role       = aws_iam_role.pipeline_role.name
  policy_arn = aws_iam_policy.lake_access.arn
}

# Optional RDS PostgreSQL placeholder. Disabled by default so planning the S3/IAM template
# does not require database password values or subnet IDs.
resource "aws_db_instance" "postgres" {
  count = var.enable_rds ? 1 : 0

  identifier              = "${var.project_name}-${var.environment}-postgres"
  allocated_storage       = 50
  engine                  = "postgres"
  engine_version          = "16"
  instance_class          = var.rds_instance_class
  db_name                 = var.postgres_db
  username                = var.postgres_user
  password                = var.postgres_password
  skip_final_snapshot     = true
  publicly_accessible     = false
  storage_encrypted       = true
  backup_retention_period = 7
}

# Redshift/EKS can be added here when the portfolio project needs a cloud-scale variant.
