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
uv sync --all-packages
make lint
make test
```
