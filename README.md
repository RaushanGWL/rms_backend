# Restaurant Management SaaS Backend

Initial FastAPI backend foundation for a multi-tenant restaurant management platform. It uses local PostgreSQL with Docker for development and Supabase PostgreSQL for production.

## Requirements

- Python 3.9+
- Docker Desktop with Docker Compose
- Optional: a Supabase project for production

## Local setup

1. Create and activate a virtual environment, then install dependencies:

   ```sh
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env`. The checked-in values run PostgreSQL in Docker locally.

3. Start local PostgreSQL:

   ```sh
   docker compose up -d db
   docker compose ps
   ```

4. Apply migrations and start the API:

   ```sh
   alembic upgrade head
   uvicorn app.main:app --reload
   ```

The API listens at <http://localhost:8000>. Stop PostgreSQL with `docker compose down`; keep `postgres_data` by omitting `-v`.

## Demo menu data

After applying migrations, insert a repeatable demo restaurant, branch, categories, and menu items:

```sh
python -m scripts.seed_demo_data
```

Then open:

```text
GET http://localhost:8000/api/v1/public/restaurants/spice-route/branches/downtown/menu
```

## Production Supabase setup

Set these values in the deployment environment:

```text
APP_DEBUG=false
DATABASE_URL=postgresql+psycopg://postgres.PROJECT_REF:DB_PASSWORD@HOST:5432/postgres?sslmode=require
JWT_SECRET_KEY=a-unique-production-secret
```

Use the Direct connection for migrations and a Transaction pooler for serverless or short-lived API processes when appropriate. URL-encode special characters in the database password.

Never commit real Supabase credentials. Local `.env` remains for local development.

## Endpoints

- `GET /` - application name and version
- `GET /api/v1/health` - API process health
- `GET /api/v1/health/db` - PostgreSQL connection health
- `/docs` - interactive Swagger UI
- `/openapi.json` - OpenAPI schema

## Configuration and security

Settings are loaded from `.env` and environment variables. Configure `CORS_ORIGINS` as a JSON list of exact origins; wildcard origins are rejected. For deployment, set `APP_DEBUG=false`, provide a unique `JWT_SECRET_KEY`, configure the Supabase database URL, and set only trusted frontend origins.

JWT and Argon2 dependencies are included for the planned authentication phase, but authentication is not implemented. Tenant context must later be resolved from authenticated membership, not a client-provided tenant identifier. Tenant-owned tables and PostgreSQL Row-Level Security policies will be designed with the future data model.

The reusable password-hashing and JWT helpers live in `app/core/security.py`; route-level authentication and tenant membership authorization should be added together with the user/membership schema.

## Database migrations

Local schema changes are managed with Alembic:

```sh
# Edit SQLAlchemy models
alembic revision --autogenerate -m "describe schema change"
# Review the generated migration under alembic/versions/
alembic upgrade head
```

Commit the migration file. Before deploying the updated API, set `DATABASE_URL` to Supabase and run:

```sh
alembic upgrade head
```

This applies pending migrations to Supabase. Local and Supabase databases do not synchronize automatically or copy data between them.

## Tests

Run the smoke tests with `pytest`. The current tests do not require a running database.
