variable "aws_region" {
  type        = string
  description = "AWS region for optional extension."
  default     = "us-east-1"
}

variable "environment" {
  type        = string
  description = "Environment name."
  default     = "dev"
}

variable "project_name" {
  type        = string
  description = "Project name prefix."
  default     = "retail-revenue-intelligence-platform"
}

variable "bucket_suffix" {
  type        = string
  description = "Globally unique S3 bucket suffix."
}

variable "enable_rds" {
  type        = bool
  description = "Whether to create the optional RDS PostgreSQL placeholder."
  default     = false
}

variable "postgres_db" {
  type    = string
  default = "retail_dw"
}

variable "postgres_user" {
  type    = string
  default = "retail_user"
}

variable "postgres_password" {
  type        = string
  description = "RDS password supplied securely via TF_VAR_postgres_password or a secrets manager workflow."
  sensitive   = true
  default     = null
}

variable "rds_instance_class" {
  type    = string
  default = "db.t4g.micro"
}
