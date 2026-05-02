.PHONY: install dev-install run run-api run-a2a test test-cov lint format typecheck evals clean

# ─── Setup ─────────────────────────────────────────────────────────────────────

install:  ## Install production dependencies
	uv sync

dev-install:  ## Install all dependencies including dev
	uv sync --all-groups

setup: dev-install  ## Full project setup (alias for dev-install)
	cp -n .env.example .env || true
	@echo "✅ Project ready. Edit .env to configure secrets."

# ─── Running ───────────────────────────────────────────────────────────────────

run: run-api  ## Default: start API mode

run-api:  ## Start the REST API server (port 8000)
	uv run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

run-a2a:  ## Start the A2A server (port 8001)
	uv run uvicorn app.a2a:a2a_app --host 0.0.0.0 --port 8001 --reload

run-all:  ## Start both API and A2A servers concurrently
	$(MAKE) run-api & $(MAKE) run-a2a

# ─── Testing ───────────────────────────────────────────────────────────────────

test:  ## Run all unit tests
	uv run pytest tests/

test-cov:  ## Run tests with coverage report
	uv run pytest tests/ --cov=app --cov-report=term-missing --cov-report=html

test-unit:  ## Run unit tests only
	uv run pytest tests/unit/

test-integration:  ## Run integration tests only
	uv run pytest tests/integration/

# ─── Evals ─────────────────────────────────────────────────────────────────────

evals:  ## Run evaluation harness
	uv run python -m evals.review_eval

# ─── Code Quality ──────────────────────────────────────────────────────────────

lint:  ## Lint with ruff
	uv run ruff check app/ tests/ evals/

format:  ## Format code with ruff
	uv run ruff format app/ tests/ evals/

format-check:  ## Check formatting without writing changes
	uv run ruff format --check app/ tests/ evals/

typecheck:  ## Run mypy type checks
	uv run mypy app/

check: lint format-check typecheck  ## Run all code quality checks

fix: format lint --fix  ## Auto-fix lint and format issues
	uv run ruff check --fix app/ tests/ evals/
	uv run ruff format app/ tests/ evals/

# ─── Cleanup ───────────────────────────────────────────────────────────────────

clean:  ## Remove build artifacts and caches
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf .coverage htmlcov/ .pytest_cache/ .mypy_cache/ .ruff_cache/

# ─── Help ──────────────────────────────────────────────────────────────────────

help:  ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

.DEFAULT_GOAL := help
