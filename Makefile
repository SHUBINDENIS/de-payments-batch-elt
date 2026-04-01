PYTHON ?= python3
DATE ?= 2026-01-01
START ?= 2026-01-01
END ?= 2026-01-03
TABLE ?= mart_daily_payments
LIMIT ?= 20

.PHONY: bootstrap install up down logs lint test validate ci run backfill inspect airflow-test airflow-backfill help

bootstrap:
	@test -f .env || cp .env.example .env
	@echo "Local environment prepared."

install:
	$(PYTHON) -m pip install -e ".[dev]"

up: bootstrap
	docker compose up -d --build

down:
	docker compose down --remove-orphans

logs:
	docker compose logs -f --tail=200

lint:
	$(PYTHON) -m compileall src tests scripts
	@$(PYTHON) -m ruff check src tests scripts >/dev/null 2>&1 && $(PYTHON) -m ruff check src tests scripts || true

test:
	$(PYTHON) -m pytest -q

validate:
	$(PYTHON) scripts/validate_repo.py

run:
	$(PYTHON) -m de_payments_batch_elt.cli run --date $(DATE)

backfill:
	$(PYTHON) -m de_payments_batch_elt.cli backfill --start-date $(START) --end-date $(END)

inspect:
	$(PYTHON) -m de_payments_batch_elt.cli inspect --table $(TABLE) --limit $(LIMIT)

airflow-test:
	docker compose exec airflow-scheduler airflow dags test payments_daily_elt $(DATE)

airflow-backfill:
	docker compose exec airflow-scheduler airflow dags backfill payments_daily_elt --start-date $(START) --end-date $(END)

ci: lint test validate

help:
	@printf "%s\n" \
	"bootstrap    - create .env from .env.example if missing" \
	"install      - install local package and dev dependencies" \
	"up           - start Postgres, mock API, and Airflow services" \
	"down         - stop local services" \
	"logs         - tail docker compose logs" \
	"lint         - syntax-check sources and run ruff when available" \
	"test         - run pytest suite" \
	"validate     - verify repository structure and README sections" \
	"run          - run one execution_date locally (DATE=YYYY-MM-DD)" \
	"backfill     - run a date range locally (START=YYYY-MM-DD END=YYYY-MM-DD)" \
	"inspect      - print rows from a result table (TABLE=name LIMIT=n)" \
	"airflow-test - execute the DAG for one logical date inside Airflow" \
	"airflow-backfill - run an Airflow backfill for a date range" \
	"ci           - run local CI suite"
