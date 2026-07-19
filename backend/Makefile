.PHONY: install-dev test coverage lint format quality

install-dev:
	pip install -r requirements-dev.txt

test:
	pytest

coverage:
	pytest --cov=app --cov-report=term-missing --cov-report=html

lint:
	ruff check app tests scripts
	ruff format --check app tests scripts

format:
	ruff check --fix app tests scripts
	ruff format app tests scripts

quality:
	ruff check app tests scripts
	ruff format --check app tests scripts
	pytest --cov=app --cov-report=term-missing