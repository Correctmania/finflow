# FinFlow - Fintech Microservices Platform

A production-style fintech platform built as part of the **1-Week Intern Challenge**.

## Architecture
- **Account Service** (Django REST Framework) - Port 8000
- **Processing Service** (FastAPI) - Port 8001
- Event-driven architecture using **Kafka**
- Secure internal communication using **HMAC**

## Features Implemented

### Must-Have ✅
- User registration & JWT Authentication
- Wallet and Transaction Management
- Kafka Producer (`transaction.created`)
- Kafka Consumer in Processing Service
- HMAC signed internal API calls with timestamp + nonce protection
- Docker Compose setup with Postgres, Kafka, Zookeeper, MinIO
- Swagger API documentation

### Nice-to-Have
- Audit logging ready
- Structured logging

## How to Run

```bash
# 1. Start all services
docker compose up --build

# 2. Run migrations (in new terminal)
docker compose exec account-service python manage.py migrate

# 3. Create superuser
docker compose exec account-service python manage.py createsuperuser