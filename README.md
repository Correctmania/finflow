# FinFlow - Fintech Microservices Platform

A production-style fintech platform built with two microservices for the 1-Week Intern Challenge.

## Services
- **Account Service** (Django REST) - Port 8000
- **Processing Service** (FastAPI) - Port 8001

## Quick Start

```bash
# 1. Start all services
docker compose up --build

# 2. Run migrations (in new terminal)
docker compose exec account-service python manage.py migrate

# 3. Create superuser
docker compose exec account-service python manage.py createsuperuser