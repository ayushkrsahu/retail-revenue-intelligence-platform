# Deployment Guide

## Prerequisites

On Windows, install missing local tools with:

```powershell
winget install Python.Python.3.11
winget install Docker.DockerDesktop
winget install Hashicorp.Terraform
```

After installing Python, reopen the terminal and run:

```powershell
python -m pip install -r requirements.txt
```

## Local Setup

```bash
cd retail-revenue-intelligence-platform
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
make infra-up
make all
```

## Docker Compose

Docker Compose starts PostgreSQL, MinIO, and optional Airflow services.

```bash
make infra-up
make airflow-up
```

If your machine already has PostgreSQL on `5432`, run Docker Compose with an override:

```powershell
$env:POSTGRES_PORT="55432"
docker compose --env-file .env.example up -d postgres minio create-minio-bucket
```

## Terraform Local

The local Terraform module can create Docker containers and volumes:

```bash
cd infra/terraform/local
terraform init
terraform plan
terraform apply
```

Use either Docker Compose or Terraform local for infrastructure, not both at the same time on the same ports.

## Ansible

```bash
ansible-playbook -i infra/ansible/inventory.ini infra/ansible/playbooks/setup_local.yml
ansible-playbook -i infra/ansible/inventory.ini infra/ansible/playbooks/health_check.yml
ansible-playbook -i infra/ansible/inventory.ini infra/ansible/playbooks/run_pipeline.yml
```

## Kubernetes

Kubernetes manifests are optional. For kind or minikube:

```bash
kubectl apply -f k8s/namespaces/namespace.yaml
kubectl apply -f k8s/configmaps/app-config.yaml
kubectl apply -f k8s/secrets/secrets.template.yaml
kubectl apply -f k8s/ingestion-jobs/job.yaml
kubectl apply -f k8s/dbt-runner/job.yaml
```

Before using Kubernetes, build local images and replace template secrets.
