# FastAPI Saga Microservices

A hands-on Python backend project implementing the **Saga Orchestration Pattern** using FastAPI. The project demonstrates how distributed transactions can be managed across multiple independent microservices using orchestration, retry mechanisms, idempotency checks, and compensating transactions.

## Architecture

The application consists of three independent microservices:

| Microservice | Responsibility | Port |
|---|---|---|
| Order Service | Orchestrates the order workflow and coordinates downstream services | 8000 |
| Payment Service | Processes payments and handles refund operations | 8001 |
| Inventory Service | Validates stock availability and manages inventory reservations | 8002 |

The Order Service acts as the Saga orchestrator and communicates with the Payment and Inventory services through REST APIs.

Each microservice maintains its own SQLite database.

## Key Features

- Saga orchestration for distributed transaction management.
- Independent microservices with separate databases.
- REST API communication using FastAPI and HTTPX.
- Payment processing and duplicate payment prevention.
- Inventory availability validation and stock reservation.
- Retry handling for temporary downstream service failures.
- Compensating transactions to refund payments when inventory reservation fails.
- Refund pending state management when compensation fails.
- Idempotency checks to handle repeated requests safely.
- Exception handling for inter-service communication failures.

## Project Structure

```text
Saga/
│
├── order_service/
│   ├── main.py
│   ├── database.py
│   └── order.db
│
├── payment_service/
│   ├── main.py
│   ├── database.py
│   └── payment.db
│
├── inventory
