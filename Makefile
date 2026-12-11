.PHONY: bootstrap install format lint typecheck test test-unit test-integration coverage check build doctor demo clean

bootstrap: ## Create an editable development installation
	python3.13 -m venv .venv
	.venv/bin/python -m pip install --upgrade pip
	.venv/bin/python -m pip install -e '.[dev]'

install: ## Install the application into the active Python environment
	python -m pip install -e .

format: ## Format Python source and tests
	ruff format src tests

lint: ## Run Ruff lint
	ruff check src tests

typecheck: ## Run strict mypy checks
	mypy

test: ## Run all credential-free tests
	pytest

test-unit: ## Run unit tests
	pytest tests/unit

test-integration: ## Run local, credential-free integration tests
	pytest tests/integration

coverage: ## Run tests with coverage enforcement
	pytest --cov=feature_builder --cov-report=term-missing

check: lint ## Run lint, format validation, type checking, and tests
	ruff format --check src tests
	mypy
	pytest

build: ## Build wheel and source distribution
	python -m build

doctor: ## Report local tool readiness
	feature-builder doctor

demo: ## Run the offline demonstration
	python -m examples.demo

clean: ## Remove disposable build/test caches only
	rm -rf build dist .pytest_cache .mypy_cache .ruff_cache htmlcov
