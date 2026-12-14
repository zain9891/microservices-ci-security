# Multi-Container Microservices App with CI Security Gates

A 3-tier microservices application (NGINX Frontend, FastAPI Backend, PostgreSQL Database) containerized with multi-stage, non-root Dockerfiles and protected by an automated GitHub Actions CI security pipeline.

## Architecture

- Frontend: NGINX (non-root user nginx, port 8080) serving static UI and proxying /api/* to Backend.
- Backend: FastAPI (non-root user appuser, port 8000) handling REST endpoints and database persistence.
- Database: PostgreSQL 16 Alpine isolated on backend_net with named volume pgdata and health checks.
- CI Pipeline (.github/workflows/ci-security.yml):
  1. Unit tests via pytest
  2. Static code analysis via SonarQube / SonarCloud
  3. Container CVE scanning via Trivy (blocks CRITICAL/HIGH vulnerabilities)
  4. Automated image push to GitHub Container Registry (GHCR)

## Local Quick Start

1. Build and start all services:
   docker compose up -d --build

2. Verify container health and non-root execution:
   docker compose ps
   docker exec ms-backend whoami
   docker exec ms-frontend whoami

3. Access the web UI at http://localhost:8080
