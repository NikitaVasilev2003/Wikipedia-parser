.PHONY: help build up down restart logs shell test test-cov clean install-dev

# Default target
help:
	@echo "Available commands:"
	@echo "  build      - Build Docker images"
	@echo "  up         - Start all services (app + database)"
	@echo "  down       - Stop and remove all services"
	@echo "  restart    - Restart all services"
	@echo "  logs       - Show logs from all services"
	@echo "  logs-app   - Show logs from app service only"
	@echo "  logs-db    - Show logs from database service only"
	@echo "  shell      - Open shell in app container"
	@echo "  db-shell   - Open shell in database container"
	@echo "  test       - Run tests with coverage"
	@echo "  test-cov   - Run tests with detailed coverage report"
	@echo "  clean      - Remove all containers, images, and volumes"
	@echo "  install-dev - Install development dependencies with Poetry"
APPLICATION_NAME = app.main

# Docker commands
build:
	docker compose build
run:  ##@Application Run application server
	poetry run python3 -m $(APPLICATION_NAME)

up:
	docker compose up -d

down:
	docker compose down

restart:
	docker compose restart

logs:
	docker compose logs -f

logs-app:
	docker compose logs -f app

logs-db:
	docker compose logs -f db

shell:
	docker compose exec app /bin/bash

db-shell:
	docker compose exec db psql -U postgres -d wikidb

# Testing commands
test:
	poetry run pytest

test-cov:
	poetry run pytest --cov=app --cov-report=term-missing
test-cov-html:
	poetry run pytest --cov=app --cov-report=html

# Development commands
install-dev:
	poetry install

# Cleanup commands
clean:
	docker compose down -v --rmi all
	docker system prune -f
