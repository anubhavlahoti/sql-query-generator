.PHONY: test test-unit test-integration test-coverage lint format clean help

help:  ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

install:  ## Install production dependencies
	pip install -r requirements.txt

install-dev:  ## Install development dependencies
	pip install -r requirements.txt
	pip install -r requirements-dev.txt

test:  ## Run all tests
	pytest -v

test-unit:  ## Run only unit tests
	pytest tests/unit/ -v

test-integration:  ## Run only integration tests
	pytest tests/integration/ -v

test-coverage:  ## Run tests with coverage report
	pytest --cov=. --cov-report=html --cov-report=term-missing

test-fast:  ## Run tests without coverage
	pytest -v --no-cov

lint:  ## Run code linting
	flake8 .
	black --check .
	isort --check-only .

format:  ## Format code with black and isort
	black .
	isort .

type-check:  ## Run type checking with mypy
	mypy .

quality:  ## Run all code quality checks
	make lint
	make type-check

clean:  ## Clean up generated files
	rm -rf .pytest_cache
	rm -rf htmlcov
	rm -rf .coverage
	rm -rf *.egg-info
	rm -rf dist
	rm -rf build
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name '*.pyc' -delete
	find . -type f -name '*.pyo' -delete

run:  ## Run the development server
	python main.py

run-prod:  ## Run the production server
	gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app

docker-build:  ## Build Docker image
	docker build -t sql-query-generator-backend .

docker-run:  ## Run Docker container
	docker run -p 8000:8000 sql-query-generator-backend
