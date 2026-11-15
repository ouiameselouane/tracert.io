PYTHON := .venv/bin/python
PIP := .venv/bin/pip
PHASE ?= baseline

.PHONY: help venv up down wait grants bootstrap baseline benchmark plans tune compare test

help:
	@echo "make up | wait | grants | bootstrap | baseline | plans | tune | benchmark | compare | test | down"

venv:
	python3 -m venv .venv
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt

up:
	docker compose up -d oracle

down:
	docker compose down

wait:
	docker compose up --wait oracle

grants:
	$(PYTHON) -m src.tracert_lab.admin_setup

bootstrap: grants
	$(PYTHON) -m src.tracert_lab.bootstrap

baseline:
	$(PYTHON) -m src.tracert_lab.benchmark --label baseline

benchmark:
	$(PYTHON) -m src.tracert_lab.benchmark --label optimized

plans:
	$(PYTHON) -m src.tracert_lab.plans --phase $(PHASE)

tune:
	$(PYTHON) -m src.tracert_lab.apply_sql sql/20_tuning.sql

compare:
	$(PYTHON) -m src.tracert_lab.compare results/baseline/summary.json results/optimized/summary.json

test:
	$(PYTHON) -m pytest -q
