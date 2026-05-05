output "lake_buckets" {
  description = "S3 data lake buckets by zone."
  value = {
    for zone, bucket in aws_s3_bucket.lake_zone : zone => bucket.bucket
  }
}

output "pipeline_role_arn" {
  description = "IAM role for future pipeline compute."
  value       = aws_iam_role.pipeline_role.arn
}

output "rds_endpoint" {
  description = "Optional RDS endpoint when enable_rds is true."
  value       = var.enable_rds ? aws_db_instance.postgres[0].endpoint : null
}
