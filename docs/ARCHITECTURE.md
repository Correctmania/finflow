# FinFlow Architecture Documentation

## System Overview
FinFlow is a microservices-based fintech platform demonstrating event-driven architecture, secure inter-service communication, and containerized deployment.

## Services

### 1. Account Service (Django)
- Handles user management, authentication (JWT), wallets, and transactions
- Publishes events to Kafka when transactions are created
- Exposes REST APIs with Swagger documentation
- Receives status updates from Processing Service via HMAC-protected endpoints

### 2. Processing Service (FastAPI)
- Consumes `transaction.created` events from Kafka
- Simulates payment processing
- Updates transaction status back to Account Service using secure HMAC signatures

## Event-Driven Flow
1. User creates a transaction via Account Service
2. Account Service saves transaction and publishes `transaction.created` event to Kafka
3. Processing Service consumes the event
4. Processing Service processes the transaction (mock)
5. Processing Service calls Account Service's HMAC-protected endpoint to update status
6. Transaction status updated to `COMPLETED` or `FAILED`

## Security Model
- **External Clients**: JWT Bearer Token Authentication
- **Internal Services**: HMAC Signature with Timestamp + Nonce (replay protection)
- Timestamp tolerance: 5 minutes

## Technologies
- Django REST Framework + SimpleJWT
- FastAPI
- Kafka (event bus)
- PostgreSQL
- MinIO (document storage)
- Docker Compose

## Future Improvements
- Add audit logging with PII scrubbing
- Implement real payment gateway integration
- Add Prometheus metrics
- Contract testing between services

---

**How to create the file:**

1. Create folder: `docs`
2. Inside it, create file: `ARCHITECTURE.md`
3. Paste the content above
4. Save

---

After creating it, reply with **"Done"** and I’ll give you the final checklist + next recommendations. 

Go ahead!