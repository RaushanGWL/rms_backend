# Restaurant Management SaaS Backend

Initial FastAPI backend foundation for a multi-tenant restaurant management platform. The project uses one shared PostgreSQL database and intentionally contains no business tables or authentication flows yet.

## Requirements

- Python 3.9+
- Docker Desktop with Docker Compose

## Local setup

1. Create and activate a virtual environment, then install dependencies:

   ```sh
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env`. The checked-in example values are for local development only. Replace `POSTGRES_PASSWORD` and the matching password in `DATABASE_URL` together if you change the development password. Never use these values in a deployed environment.

3. Start PostgreSQL and wait for its health check:

   ```sh
   docker compose up -d db
   docker compose ps
   ```

4. Start the API locally:

   ```sh
   uvicorn app.main:app --reload
   ```

The API listens at <http://localhost:8000>. Stop PostgreSQL with `docker compose down`; the named volume preserves its data. To delete the database volume as well, use `docker compose down -v`.

## Endpoints

- `GET /` - application name and version
- `GET /api/v1/health` - API process health
- `GET /api/v1/health/db` - PostgreSQL connection health
- `/docs` - interactive Swagger UI
- `/openapi.json` - OpenAPI schema

## Configuration and security

Settings are loaded from `.env` and environment variables. Configure `CORS_ORIGINS` as a JSON list of exact origins; wildcard origins are rejected. For deployment, set `APP_DEBUG=false`, provide a unique `JWT_SECRET_KEY`, configure the database URL, and set only trusted frontend origins. Secrets must be supplied through the deployment environment or secret manager, not committed to source control.

JWT and Argon2 dependencies are included for the planned authentication phase, but authentication is not implemented. Tenant context must later be resolved from authenticated membership, not a client-provided tenant identifier. Tenant authorization and request validation should remain separate. Tenant-owned tables and PostgreSQL Row-Level Security policies will be designed with the future data model; this scaffold does not claim tenant isolation before those controls exist.

## Migrations and tests

Create a migration after adding SQLAlchemy models:

```sh
alembic revision --autogenerate -m "describe schema change"
alembic upgrade head
```

Run the smoke tests with `pytest`. The current tests do not require a running database.