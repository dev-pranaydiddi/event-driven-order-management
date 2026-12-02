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

## Try registration and login locally

For your locally installed PostgreSQL, keep `ORDER_APP_DATABASE_URL` in `.env`
pointed at `localhost:5432/order_management`. Generate a local signing key and
paste the output into `.env` as `ORDER_APP_JWT_SECRET` if it is missing:

```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(32))"
```

Restart the API after changing `.env`. In Swagger UI, send an `email` and
`password` to `POST /auth/register` (15–128 characters for a new password).
The optional `role` defaults to `CUSTOMER`. Select `ADMIN` after authorizing
Swagger with an existing admin's bearer token.
Then send the same JSON fields to `POST /auth/login` to get a 30-minute bearer
token. In Swagger UI, click **Authorize**, paste the access token, then run
`GET /users/me` to verify that the token returns your public profile. These
routes use the existing `users` table.

## Try the product catalog locally

Create an admin account with the interactive command below. Use a fresh email
and log in through `POST /auth/login`.

```powershell
.\.venv\Scripts\python.exe -m app.create_admin
```

Paste the admin token into Swagger's **Authorize** dialog. Use `POST /products`
with `sku`, `name`, `price` and an optional `description`. SKUs are
case-sensitive and duplicate SKUs return `409`. Anyone can browse active
products through `GET /products` with optional `limit` and `offset`.

## Adjust product inventory

Run `alembic upgrade head` to fill in any missing inventory rows for existing
products. New products start with zero available and zero reserved units.
Call `GET /products/{product_id}/inventory` with the product UUID to see its
quantities. With an admin token, call `PATCH /products/{product_id}/inventory`
with `{"delta": 10}` to add stock or `{"delta": -3}` to remove it. An
adjustment that exceeds available stock returns `409`.

## Create users with a role

After signing in as an admin, call `POST /users` with `email`, `password`,
and `role`. The role is required and accepts `CUSTOMER` or `ADMIN`. The
new account can then sign in with its own credentials through `POST /auth/login`.
Unauthenticated signup through `POST /auth/register` creates customer accounts.

