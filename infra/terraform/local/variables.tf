variable "project_name" {
  type        = string
  description = "Local project prefix."
  default     = "retail-revenue-intelligence-platform"
}

variable "network_name" {
  type        = string
  description = "Docker network name."
  default     = "retail-platform"
}

variable "postgres_db" {
  type        = string
  description = "Local PostgreSQL database."
  default     = "retail_dw"
}

variable "postgres_user" {
  type        = string
  description = "Local PostgreSQL user."
  default     = "retail_user"
}

variable "postgres_password" {
  type        = string
  description = "Local-only PostgreSQL password. Override via TF_VAR_postgres_password for non-demo use."
  sensitive   = true
  default     = "retail_password"
}

variable "postgres_port" {
  type        = number
  description = "Host PostgreSQL port."
  default     = 5432
}

variable "minio_access_key" {
  type        = string
  description = "Local MinIO access key. Keep real secrets out of Git."
  sensitive   = true
}

variable "minio_secret_key" {
  type        = string
  description = "Local MinIO secret key. Keep real secrets out of Git."
  sensitive   = true
}

variable "minio_api_port" {
  type        = number
  description = "Host MinIO API port."
  default     = 9000
}

variable "minio_console_port" {
  type        = number
  description = "Host MinIO console port."
  default     = 9001
}
