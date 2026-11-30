PYTHON ?= python3.11
VENV   := .venv
BIN    := $(VENV)/bin

.PHONY: help setup check test lint clean docker-build docker-check

help:
	@echo "make setup         Crée .venv et installe les dépendances"
	@echo "make check         Vérifie l'environnement (versions, imports, graine)"
	@echo "make test          Lance les tests"
	@echo "make lint          Vérifie le style (ruff)"
	@echo "make docker-build  Construit l'image Docker"
	@echo "make docker-check  Lance la vérification dans Docker"
	@echo "make clean         Supprime .venv et les caches"

setup:
	$(PYTHON) -m venv $(VENV)
	$(BIN)/pip install --upgrade pip
	$(BIN)/pip install -r requirements-dev.txt
	@test -f .env || cp .env.example .env

check:
	$(BIN)/python scripts/check_env.py

test:
	$(BIN)/pytest -q

lint:
	$(BIN)/ruff check .

docker-build:
	docker build -t projet-pfa .

docker-check:
	docker run --rm projet-pfa

clean:
	rm -rf $(VENV) .pytest_cache .ruff_cache
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
