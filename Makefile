UV ?= uv

.PHONY: sync lint format test run-auth run-submission run-classifier run-all

sync:
	$(UV) sync --all-packages

lint:
	$(UV) run ruff check .

format:
	$(UV) run ruff format .

test:
	$(UV) run pytest

run-auth:
	$(UV) run --package auth-service uvicorn --app-dir services/auth-service/src auth_service.main:app --reload --port 8001

run-submission:
	$(UV) run --package submission-service uvicorn --app-dir services/submission-service/src submission_service.main:app --reload --port 8002

run-classifier:
	$(UV) run --package classifier-service uvicorn --app-dir services/classifier-service/src classifier_service.main:app --reload --port 8003

run-all:
	@bash -lc 'trap "kill 0" INT TERM EXIT; \
	$(UV) run --package auth-service uvicorn --app-dir services/auth-service/src auth_service.main:app --reload --port 8001 & \
	$(UV) run --package submission-service uvicorn --app-dir services/submission-service/src submission_service.main:app --reload --port 8002 & \
	$(UV) run --package classifier-service uvicorn --app-dir services/classifier-service/src classifier_service.main:app --reload --port 8003 & \
	wait'
