# Testing and Code Quality

## Backend

```bash
cd backend
source .venv/bin/activate

ruff format --check app tests scripts
ruff check app tests scripts
python -m compileall app scripts
pytest
pytest --cov=app --cov-report=term-missing --cov-report=html
alembic check
```

Backend HTML coverage:

```text
backend/htmlcov/index.html
```

## Frontend

```bash
cd frontend

npm run format:check
npm run lint
npm run typecheck
npm run test:run
npm run test:coverage
npm run build
```

Frontend HTML coverage:

```text
frontend/coverage/index.html
```

## Docker smoke test

```bash
docker compose up --build -d
docker compose ps -a

curl --fail http://127.0.0.1:8080/api/health
curl --fail http://127.0.0.1:8080/api/health/database
curl --fail http://127.0.0.1:8080/api/semantic/status
```

## Continuous integration

GitHub Actions executes backend, frontend, Docker build, and smoke-test checks for pushes and pull requests.

Tests must not rely on downloading the embedding model or connecting to a live Chroma instance. External AI and vector services are mocked in unit and API tests.