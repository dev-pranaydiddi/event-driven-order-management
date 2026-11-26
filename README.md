# Event-Driven Order Management & Transaction Processing System

FastAPI backend for reliable order placement, inventory reservation, simulated
payment processing, and event-driven notifications.

## Current milestone

The Day 1 foundation includes:

- Python 3.12 project configuration
- FastAPI application factory and health endpoints
- PostgreSQL 17 container
- SQLAlchemy engine and session factory
- Alembic migration environment
- Pytest smoke tests

## Local setup (Windows PowerShell)

```powershell
Copy-Item .env.example .env
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
docker compose up -d db
alembic upgrade head
uvicorn app.main:app --reload
```

Open Swagger UI at <http://localhost:8000/docs>.

Run tests with:

```powershell
pytest
```

## Docker setup

```powershell
docker compose up --build
docker compose run --rm api alembic upgrade head
```

Endpoints:

- `GET /health` checks that the API process is alive.
- `GET /health/ready` checks that PostgreSQL is reachable.

