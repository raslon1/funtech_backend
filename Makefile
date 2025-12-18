# Makefile

# Variables
PYTHON := python3
PIP := pip3
DOCKER_COMPOSE := docker-compose

# Help target
.PHONY: help
help: ## Show this help
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-30s\033[0m %s\n", $$1, $$2}'

# Setup and installation
.PHONY: install
install: ## Install dependencies
	$(PIP) install -r requirements.txt


# Database migrations
.PHONY: migrate
migrate: ## Run database migrations
	alembic upgrade head

.PHONY: migrate-downgrade
migrate-downgrade: ## Downgrade last database migration
	alembic downgrade -1

.PHONY: migrate-create
migrate-create: ## Create new database migration
	@read -p "Enter migration name: " name; \
	alembic revision --autogenerate -m "$$name"

# Docker operations
.PHONY: up
up: ## Start all services with Docker Compose
	$(DOCKER_COMPOSE) up --build

.PHONY: down
down: ## Stop all services
	$(DOCKER_COMPOSE) down

.PHONY: logs
logs: ## View logs for all services
	$(DOCKER_COMPOSE) logs -f

.PHONY: logs-api
logs-api: ## View logs for API service
	$(DOCKER_COMPOSE) logs -f api

.PHONY: logs-db
logs-db: ## View logs for database service
	$(DOCKER_COMPOSE) logs -f db

.PHONY: logs-worker
logs-worker: ## View logs for worker service
	$(DOCKER_COMPOSE) logs -f worker

.PHONY: logs-consumer
logs-consumer: ## View logs for consumer service
	$(DOCKER_COMPOSE) logs -f consumer

# Code quality
.PHONY: format
format: ## Format code with black
	black ./app

.PHONY: lint
lint: ## Lint code with flake8
	flake8 ./app

# Cleanup
.PHONY: clean
clean: ## Clean temporary files and caches
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	rm -rf *.egg-info/
	rm -rf .pytest_cache/
	rm -rf htmlcov/
	rm -rf .coverage

.PHONY: clean-docker
clean-docker: ## Remove Docker containers, networks, and volumes
	$(DOCKER_COMPOSE) down -v --remove-orphans