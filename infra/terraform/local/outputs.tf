output "postgres_connection" {
  description = "Local PostgreSQL connection details."
  value = {
    host     = "localhost"
    port     = var.postgres_port
    database = var.postgres_db
    user     = var.postgres_user
  }
}

output "minio_endpoints" {
  description = "Local MinIO endpoints."
  value = {
    api     = "http://localhost:${var.minio_api_port}"
    console = "http://localhost:${var.minio_console_port}"
  }
}

output "docker_network" {
  description = "Docker network created for the platform."
  value       = docker_network.retail_platform.name
}
