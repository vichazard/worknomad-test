# Photo Classification Platform

Monorepo scaffold for a microservices-based photo classification platform.

## Services

- `services/auth-service` - registration, login, and auth token concerns
- `services/submission-service` - profile/photo submission workflows
- `services/classifier-service` - classification API
- `shared` - reusable utilities shared across services

## Baseline tooling

- Python: FastAPI + Pydantic
- Dependency manager: uv (workspace)
- Linting: ruff
- Testing: pytest
- ORM/migrations target: SQLAlchemy + Alembic (next step)

## Quick start

```bash
cp .env.example .env
uv sync --all-packages
make upgrade
make lint
make test
```

The app and Alembic read the database connection from `.env` via `DATABASE_URL`.

For separate deployments, each service also includes its own `.env.example` under:
- `services/auth-service/.env.example`
- `services/submission-service/.env.example`
- `services/classifier-service/.env.example`

Database connection is read from `DATABASE_URL` (legacy `APP_DATABASE_URL` is also accepted).

See database schema/migration/indexing rationale in `docs/database-design.md`.
See safety rules and security controls in `docs/safety-rules.md`.

## Docker Compose stack

The repository includes Dockerfiles for all services and a compose stack for:
- `auth-service`
- `submission-service`
- `classifier-service`
- `postgres-db`
- `minio`

Run:

```bash
docker compose up --build
```

Database migrations run automatically via the one-shot `migrate` service before app services start.

Service env examples:
- `services/auth-service/.env.example` (local)
- `services/submission-service/.env.example` (local)
- `services/classifier-service/.env.example` (local)
- `services/*/.env.docker.example` (container-network defaults)
