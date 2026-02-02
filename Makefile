.PHONY: help install dev test lint build clean seed docker-up docker-down docker-build docker-logs migrate

# Default target
help:
	@echo "SynOPS360 Development Commands"
	@echo "=============================="
	@echo ""
	@echo "Development:"
	@echo "  make install     - Install all dependencies"
	@echo "  make dev         - Start development servers"
	@echo "  make dev-api     - Start API server only"
	@echo "  make dev-web     - Start web frontend only"
	@echo ""
	@echo "Testing & Quality:"
	@echo "  make test        - Run all tests"
	@echo "  make test-api    - Run API tests"
	@echo "  make test-web    - Run web tests"
	@echo "  make lint        - Run all linters"
	@echo "  make lint-api    - Lint API code"
	@echo "  make lint-web    - Lint web code"
	@echo "  make format      - Format all code"
	@echo ""
	@echo "Build & Deploy:"
	@echo "  make build       - Build all projects"
	@echo "  make clean       - Clean build artifacts"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-up   - Start all containers"
	@echo "  make docker-down - Stop all containers"
	@echo "  make docker-build- Rebuild containers"
	@echo "  make docker-logs - View container logs"
	@echo ""
	@echo "Database:"
	@echo "  make migrate     - Run database migrations"
	@echo "  make seed        - Seed database with demo data"
	@echo "  make db-reset    - Reset database (WARNING: destroys data)"

# ===========================================
# Installation
# ===========================================
install: install-api install-web
	@echo "All dependencies installed"

install-api:
	@echo "Installing API dependencies..."
	cd services/api && pip install -e ".[dev]"

install-web:
	@echo "Installing web dependencies..."
	cd apps/web && npm install

# ===========================================
# Development
# ===========================================
dev:
	@echo "Starting development servers..."
	@make -j2 dev-api dev-web

dev-api:
	@echo "Starting API server..."
	cd services/api && uvicorn syn360_api.main:app --reload --host 0.0.0.0 --port 8000

dev-web:
	@echo "Starting web frontend..."
	cd apps/web && npm run dev

# ===========================================
# Testing
# ===========================================
test: test-api test-web
	@echo "All tests completed"

test-api:
	@echo "Running API tests..."
	cd services/api && pytest -v

test-web:
	@echo "Running web tests..."
	cd apps/web && npm test

# ===========================================
# Linting & Formatting
# ===========================================
lint: lint-api lint-web
	@echo "All linting completed"

lint-api:
	@echo "Linting API code..."
	cd services/api && ruff check src tests
	cd services/api && mypy src

lint-web:
	@echo "Linting web code..."
	cd apps/web && npm run lint

format:
	@echo "Formatting code..."
	cd services/api && ruff format src tests
	cd apps/web && npm run format

# ===========================================
# Build
# ===========================================
build: build-api build-web
	@echo "All builds completed"

build-api:
	@echo "Building API..."
	cd services/api && pip install build && python -m build

build-web:
	@echo "Building web frontend..."
	cd apps/web && npm run build

# ===========================================
# Docker
# ===========================================
docker-up:
	@echo "Starting Docker containers..."
	docker compose up -d

docker-up-build:
	@echo "Building and starting Docker containers..."
	docker compose up -d --build

docker-down:
	@echo "Stopping Docker containers..."
	docker compose down

docker-build:
	@echo "Building Docker images..."
	docker compose build

docker-logs:
	docker compose logs -f

docker-seed:
	@echo "Running seed with Docker..."
	docker compose --profile seed up seed

# ===========================================
# Database
# ===========================================
migrate:
	@echo "Running database migrations..."
	cd services/api && alembic upgrade head

migrate-create:
	@echo "Creating new migration..."
	cd services/api && alembic revision --autogenerate -m "$(name)"

seed:
	@echo "Seeding database..."
	cd services/seed && python seed_data.py

db-reset:
	@echo "WARNING: This will destroy all data!"
	@read -p "Are you sure? [y/N] " confirm && [ "$$confirm" = "y" ]
	docker compose down -v
	docker compose up -d db
	sleep 5
	make migrate
	make seed

# ===========================================
# Cleanup
# ===========================================
clean:
	@echo "Cleaning build artifacts..."
	rm -rf apps/web/.next
	rm -rf apps/web/node_modules
	rm -rf services/api/.venv
	rm -rf services/api/dist
	rm -rf services/api/*.egg-info
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .mypy_cache -exec rm -rf {} + 2>/dev/null || true
	@echo "Clean completed"
