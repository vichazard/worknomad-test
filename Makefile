UV ?= uv

.PHONY: sync lint format test migrate upgrade downgrade run-auth run-submission run-classifier run-all

sync:
	$(UV) sync --all-packages

lint:
	$(UV) run ruff check .

format:
	$(UV) run ruff format .

test:
	$(UV) run pytest

migrate:
	$(UV) run alembic revision --autogenerate -m "$(m)"

upgrade:
	$(UV) run alembic upgrade head

downgrade:
	$(UV) run alembic downgrade -1

run-auth:
	SERVICE_ENV_FILE=services/auth-service/.env $(UV) run --package auth-service uvicorn --app-dir services/auth-service/src auth_service.main:app --reload --port 8001

run-submission:
	SERVICE_ENV_FILE=services/submission-service/.env $(UV) run --package submission-service uvicorn --app-dir services/submission-service/src submission_service.main:app --reload --port 8002

run-classifier:
	SERVICE_ENV_FILE=services/classifier-service/.env $(UV) run --package classifier-service uvicorn --app-dir services/classifier-service/src classifier_service.main:app --reload --port 8003

run-all:
	@bash -lc 'trap "kill 0" INT TERM EXIT; \
	SERVICE_ENV_FILE=services/auth-service/.env $(UV) run --package auth-service uvicorn --app-dir services/auth-service/src auth_service.main:app --reload --port 8001 & \
	SERVICE_ENV_FILE=services/submission-service/.env $(UV) run --package submission-service uvicorn --app-dir services/submission-service/src submission_service.main:app --reload --port 8002 & \
	SERVICE_ENV_FILE=services/classifier-service/.env $(UV) run --package classifier-service uvicorn --app-dir services/classifier-service/src classifier_service.main:app --reload --port 8003 & \
	wait'
