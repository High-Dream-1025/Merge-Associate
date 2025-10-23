# =============================================================================
# Merge Amazon Associates Integration - Makefile
# =============================================================================
#
# Convenient commands for development and deployment
#
# Usage: make [target]
#
# =============================================================================

.PHONY: help install test run docker clean docs

# Default target
.DEFAULT_GOAL := help

# Colors for output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[1;33m
NC := \033[0m

help: ## Show this help message
	@echo "$(BLUE)Merge Amazon Associates Integration - Make Commands$(NC)"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""

# =============================================================================
# Setup & Installation
# =============================================================================

install: ## Install dependencies in virtual environment
	@echo "$(BLUE)Installing dependencies...$(NC)"
	python3 -m venv venv
	./venv/bin/pip install --upgrade pip
	./venv/bin/pip install -r requirements.txt
	@echo "$(GREEN)✓ Dependencies installed$(NC)"

setup: ## Initial setup (env file, keys, database)
	@echo "$(BLUE)Running setup...$(NC)"
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo "$(YELLOW)⚠️  Edit .env with your settings$(NC)"; \
	fi
	@./scripts/generate_keys.py
	@echo "$(GREEN)✓ Setup complete$(NC)"

keys: ## Generate new security keys
	@./scripts/generate_keys.py

# =============================================================================
# Database
# =============================================================================

db-migrate: ## Create new database migration
	@echo "$(BLUE)Creating migration...$(NC)"
	alembic revision --autogenerate -m "$(name)"

db-upgrade: ## Apply database migrations
	@echo "$(BLUE)Applying migrations...$(NC)"
	alembic upgrade head
	@echo "$(GREEN)✓ Migrations applied$(NC)"

db-downgrade: ## Rollback last migration
	@echo "$(YELLOW)Rolling back migration...$(NC)"
	alembic downgrade -1

db-reset: ## Reset database (WARNING: deletes all data)
	@echo "$(YELLOW)⚠️  This will delete all data! Press Ctrl+C to cancel...$(NC)"
	@sleep 3
	alembic downgrade base
	alembic upgrade head
	@echo "$(GREEN)✓ Database reset$(NC)"

# =============================================================================
# Development
# =============================================================================

run: ## Start API server (development)
	@echo "$(BLUE)Starting API server...$(NC)"
	uvicorn app.main:app --reload --port 8000

run-worker: ## Start Celery worker
	@echo "$(BLUE)Starting Celery worker...$(NC)"
	celery -A app.tasks.celery_app worker --loglevel=info

run-beat: ## Start Celery beat scheduler
	@echo "$(BLUE)Starting Celery beat...$(NC)"
	celery -A app.tasks.celery_app beat --loglevel=info

run-flower: ## Start Flower monitoring UI
	@echo "$(BLUE)Starting Flower...$(NC)"
	celery -A app.tasks.celery_app flower --port=5555

dev: ## Start all development services (requires tmux)
	@echo "$(BLUE)Starting all services...$(NC)"
	@tmux new-session -d -s merge 'make run' \; \
		split-window -v 'make run-worker' \; \
		split-window -h 'make run-beat' \; \
		attach
	@echo "$(GREEN)✓ All services started in tmux session 'merge'$(NC)"

# =============================================================================
# Testing
# =============================================================================

test: ## Run all tests
	@echo "$(BLUE)Running tests...$(NC)"
	pytest

test-cov: ## Run tests with coverage report
	@echo "$(BLUE)Running tests with coverage...$(NC)"
	pytest --cov=app --cov-report=html --cov-report=term
	@echo "$(GREEN)✓ Coverage report: htmlcov/index.html$(NC)"

test-watch: ## Run tests in watch mode
	@echo "$(BLUE)Running tests in watch mode...$(NC)"
	pytest-watch

test-setup: ## Test system setup
	@./scripts/test_setup.sh

# =============================================================================
# Code Quality
# =============================================================================

lint: ## Run linters (flake8, mypy)
	@echo "$(BLUE)Running linters...$(NC)"
	flake8 app/
	mypy app/

format: ## Format code with black
	@echo "$(BLUE)Formatting code...$(NC)"
	black app/
	@echo "$(GREEN)✓ Code formatted$(NC)"

check: ## Run all quality checks (lint, format, test)
	@make format
	@make lint
	@make test

# =============================================================================
# Docker
# =============================================================================

docker-build: ## Build Docker images
	@echo "$(BLUE)Building Docker images...$(NC)"
	docker-compose build
	@echo "$(GREEN)✓ Images built$(NC)"

docker-up: ## Start all services with Docker
	@echo "$(BLUE)Starting Docker services...$(NC)"
	docker-compose up -d
	@echo "$(GREEN)✓ Services started$(NC)"
	@echo "API: http://localhost:8000"
	@echo "Flower: http://localhost:5555"

docker-down: ## Stop Docker services
	@echo "$(BLUE)Stopping Docker services...$(NC)"
	docker-compose down
	@echo "$(GREEN)✓ Services stopped$(NC)"

docker-logs: ## View Docker logs
	docker-compose logs -f

docker-shell: ## Open shell in API container
	docker-compose exec api bash

docker-clean: ## Remove Docker containers and volumes
	@echo "$(YELLOW)Removing containers and volumes...$(NC)"
	docker-compose down -v
	@echo "$(GREEN)✓ Cleaned$(NC)"

# =============================================================================
# Documentation
# =============================================================================

docs: ## Open API documentation in browser
	@echo "$(BLUE)Opening API docs...$(NC)"
	@python -m webbrowser -t "http://localhost:8000/docs"

docs-serve: ## Serve documentation locally
	@echo "$(BLUE)Serving documentation...$(NC)"
	@cd docs && python -m http.server 8080

# =============================================================================
# Utilities
# =============================================================================

clean: ## Clean temporary files and caches
	@echo "$(BLUE)Cleaning...$(NC)"
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache .coverage htmlcov/ .mypy_cache/ 2>/dev/null || true
	@echo "$(GREEN)✓ Cleaned$(NC)"

logs: ## View application logs
	@tail -f logs/*.log 2>/dev/null || echo "No logs found"

shell: ## Open Python shell with app context
	@echo "$(BLUE)Opening Python shell...$(NC)"
	@python -c "from app.database import SessionLocal; from app.models import *; db = SessionLocal(); print('Database session available as: db')"

psql: ## Connect to PostgreSQL database
	@. .env && psql $$DATABASE_URL_SYNC

redis-cli: ## Connect to Redis
	@. .env && redis-cli -u $$REDIS_URL

# =============================================================================
# Deployment
# =============================================================================

prod-check: ## Check if ready for production
	@echo "$(BLUE)Checking production readiness...$(NC)"
	@echo "Checking environment variables..."
	@grep -q "DEBUG=False" .env && echo "$(GREEN)✓ DEBUG=False$(NC)" || echo "$(YELLOW)⚠ DEBUG should be False$(NC)"
	@grep -q "ENVIRONMENT=production" .env && echo "$(GREEN)✓ ENVIRONMENT=production$(NC)" || echo "$(YELLOW)⚠ ENVIRONMENT should be production$(NC)"
	@echo ""
	@echo "Checking dependencies..."
	@pip check
	@echo ""
	@echo "Running tests..."
	@pytest --quiet

deploy: ## Deploy to production (customize for your platform)
	@echo "$(YELLOW)⚠️  Customize this target for your deployment platform$(NC)"
	@echo "Examples: AWS, Heroku, DigitalOcean, etc."

# =============================================================================
# Information
# =============================================================================

status: ## Show service status
	@echo "$(BLUE)Service Status:$(NC)"
	@echo ""
	@curl -s http://localhost:8000/health 2>/dev/null && echo "$(GREEN)✓ API: Running$(NC)" || echo "$(YELLOW)⚠ API: Not running$(NC)"
	@redis-cli ping >/dev/null 2>&1 && echo "$(GREEN)✓ Redis: Running$(NC)" || echo "$(YELLOW)⚠ Redis: Not running$(NC)"
	@psql -c "SELECT 1;" >/dev/null 2>&1 && echo "$(GREEN)✓ PostgreSQL: Running$(NC)" || echo "$(YELLOW)⚠ PostgreSQL: Not running$(NC)"
	@echo ""

info: ## Show project information
	@echo "$(BLUE)Project Information:$(NC)"
	@echo ""
	@echo "Name: Merge Amazon Associates Integration"
	@echo "Version: 1.0.0"
	@echo "Python: $(shell python --version 2>&1)"
	@echo ""
	@echo "$(BLUE)Endpoints:$(NC)"
	@echo "  API: http://localhost:8000"
	@echo "  Docs: http://localhost:8000/docs"
	@echo "  Health: http://localhost:8000/health"
	@echo "  Flower: http://localhost:5555"
	@echo ""

# =============================================================================
# Quick Commands
# =============================================================================

quickstart: ## Quick start guide
	@./scripts/quickstart.sh

up: docker-up ## Alias for docker-up
down: docker-down ## Alias for docker-down
restart: docker-down docker-up ## Restart Docker services

