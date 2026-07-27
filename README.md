# SupportIQ

**AI Support Ticket Intelligence Platform**

[![CI](https://github.com/Lance-Gan/supportiq/actions/workflows/ci.yml/badge.svg)](https://github.com/Lance-Gan/supportiq/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python\&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi\&logoColor=white)
![React](https://img.shields.io/badge/React-TypeScript-61DAFB?logo=react\&logoColor=111827)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker\&logoColor=white)

SupportIQ is a full-stack support ticket intelligence platform built with FastAPI, React, MySQL, and Chroma.

It turns a customer support request into a structured analysis by:

* classifying the ticket category;
* calculating a priority score;
* detecting missing information;
* retrieving relevant knowledge articles;
* finding semantically similar resolved tickets;
* generating a retrieval-grounded reply draft;
* exposing the result through a responsive web dashboard.

The project runs locally with Docker Compose and does not require a paid AI API.

> **Project scope:** SupportIQ is a portfolio and learning project that demonstrates backend engineering, full-stack development, NLP, semantic search, vector databases, testing, Docker, and CI. It is not a production customer-support product.

---

## Table of contents

* [Demo screenshots](#demo-screenshots)
* [Key features](#key-features)
* [How the system works](#how-the-system-works)
* [Architecture](#architecture)
* [AI and retrieval pipeline](#ai-and-retrieval-pipeline)
* [Technology stack](#technology-stack)
* [Quick start with Docker](#quick-start-with-docker)
* [First-run data setup](#first-run-data-setup)
* [Local development](#local-development)
* [API overview](#api-overview)
* [Testing and code quality](#testing-and-code-quality)
* [Retrieval evaluation](#retrieval-evaluation)
* [Project structure](#project-structure)
* [Configuration](#configuration)
* [Observability and error handling](#observability-and-error-handling)
* [Security notes](#security-notes)
* [Known limitations](#known-limitations)
* [Roadmap](#roadmap)
* [Portfolio talking points](#portfolio-talking-points)
* [Acknowledgements](#acknowledgements)
* [Author](#author)

---

## Demo screenshots

### Dashboard

![SupportIQ dashboard](screenshots/01-dashboard.png)

The dashboard summarises ticket volume, status, priority, and category distribution.

### Ticket list

![Ticket list](screenshots/02-ticket-list.png)

The ticket list supports pagination, search, filtering, and sorting.

### Full ticket analysis

![Full ticket analysis](screenshots/05-full-analysis.png)

The detail page displays category, confidence, priority, missing information, retrieved knowledge, and a suggested reply.

### Hybrid retrieval scores

![Hybrid retrieval scores](screenshots/06-hybrid-scores.png)

Each related article can expose keyword, semantic, and final hybrid scores.

### Similar resolved tickets

![Similar resolved tickets](screenshots/07-similar-tickets.png)

Historical tickets are retrieved with semantic similarity to provide previous-case references.

### Knowledge base

![Knowledge base](screenshots/08-knowledge-base.png)

The knowledge base uses a lightweight list endpoint and a separate detail endpoint for full article content.

More screenshots can be documented in [`docs/screenshots.md`](docs/screenshots.md).

---

## Key features

### Ticket management

* Create, view, search, filter, and sort support tickets.
* Delete tickets through the REST API.
* Move tickets through `open`, `in_progress`, `resolved`, and `closed`.
* Use paginated API responses for scalable list views.
* Display responsive loading, empty, error, and skeleton states.

### Ticket intelligence

* Rule-based category classification.
* Confidence scoring and matched-keyword explanations.
* Priority scoring from urgency, risk, impact, and negative signals.
* Missing-information detection by ticket category.
* Versioned analysis output stored in MySQL.

### Knowledge retrieval

* TF-IDF keyword retrieval with cosine similarity.
* Dense text embeddings from `BAAI/bge-small-en-v1.5`.
* Chroma collections for knowledge articles and historical tickets.
* Weighted Reciprocal Rank Fusion for hybrid ranking.
* TF-IDF fallback when semantic search is unavailable.
* Per-result keyword, semantic, and hybrid scores.

### Suggested replies

* Uses retrieved knowledge articles as the source of response steps.
* Extracts actionable steps from Markdown knowledge content.
* Includes missing-information requests when the ticket is incomplete.
* Produces a draft for human review rather than sending automatically.

### Full-stack user experience

* React and TypeScript management interface.
* Tailwind CSS responsive layout.
* TanStack Query caching and invalidation.
* React Hook Form and Zod validation.
* Accessible dialogs, keyboard interaction, and focus handling.
* Toast notifications, global error boundaries, and accessible dialogs.

### Engineering quality

* SQLAlchemy models and Alembic migrations.
* Separate MySQL development and test databases.
* Backend unit and API integration tests with pytest.
* Frontend component and page tests with Vitest, Testing Library, and MSW.
* Structured JSON logs and request IDs.
* Unified API error envelopes.
* Docker multi-stage builds and non-root runtime containers.
* GitHub Actions CI and Dependabot.

---

## How the system works

A typical request follows this flow:

```text
Customer creates a ticket
        ↓
FastAPI validates and stores the ticket
        ↓
Rule-based category classification
        ↓
Priority scoring
        ↓
Missing-information detection
        ↓
TF-IDF retrieval
        +
BGE embedding retrieval through Chroma
        ↓
Weighted Reciprocal Rank Fusion
        ↓
Top knowledge articles
        ↓
Retrieval-grounded reply draft
        ↓
Analysis stored in MySQL
        ↓
React dashboard displays the result
```

The system also embeds historical tickets and uses the ticket vector collection to retrieve similar resolved or closed cases.

---

## Architecture

```mermaid
flowchart LR
    U[Browser] --> N[React + Nginx]
    N -->|/api| A[FastAPI API]

    A --> T[Ticket service]
    A --> K[Knowledge service]
    A --> S[Semantic search service]

    T --> M[(MySQL)]
    K --> M

    S --> E[Sentence Transformers<br/>BGE small]
    S --> C[(Chroma)]
    S --> F[TF-IDF]

    F --> R[Weighted RRF]
    C --> R

    R --> P[Analysis pipeline]
    T --> P
    K --> P

    P --> M
    P --> A
```

### Container startup order

```mermaid
flowchart TD
    DB[MySQL becomes healthy] --> MIG[Alembic migration]
    MIG --> IDX[Semantic index job]
    CH[Chroma starts] --> IDX
    IDX --> API[FastAPI starts]
    API --> WEB[React + Nginx starts]
```

MySQL is the source of truth for application data. Chroma is a derived vector index that can be rebuilt from MySQL records.

---

## AI and retrieval pipeline

### 1. Rule-based classification

The classifier compares ticket text with category-specific signals such as:

```text
charge, invoice, refund     → Billing
password, login, reset      → Account
crash, error, broken        → Bug Report
security breach, hacked     → Security
feature request, please add → Feature Request
```

The result includes:

* predicted category;
* confidence score;
* matched keywords.

This approach is transparent, deterministic, and easy to test.

### 2. Priority scoring

Priority is calculated from explainable signals such as:

* urgent or security-related phrases;
* customer or business impact;
* category risk;
* payment or data-loss signals;
* negative or time-sensitive wording.

The output includes both the priority label and the reasons behind the score.

### 3. TF-IDF retrieval

TF-IDF is used as an interpretable lexical baseline. It performs well when the query and document share exact terms, product names, invoice identifiers, or error codes.

### 4. Semantic retrieval

SupportIQ uses:

```text
Model: BAAI/bge-small-en-v1.5
Embedding dimension: 384
Vector store: Chroma
Distance space: cosine
```

Knowledge articles are embedded from:

```text
title + category + summary + content
```

Tickets are embedded from:

```text
title + description + category + priority
```

### 5. Hybrid ranking

Keyword and semantic candidates are combined with weighted Reciprocal Rank Fusion:

```text
score(document) =
keyword_weight / (rrf_k + keyword_rank)
+
semantic_weight / (rrf_k + semantic_rank)
```

Default project settings:

```text
Keyword weight: 0.35
Semantic weight: 0.65
RRF constant: 60
```

These values are configurable and should be evaluated against project-specific test queries.

### 6. Failure fallback

When Chroma or the embedding path is unavailable, the analysis pipeline falls back to TF-IDF rather than making the entire ticket-analysis feature unavailable.

Possible retrieval methods returned by the API:

```text
hybrid
tfidf_fallback
tfidf
```

### 7. Retrieval-grounded reply generation

The reply generator:

1. takes the highest-ranked knowledge articles;
2. extracts numbered or bulleted action steps;
3. adds missing-information requests;
4. includes article titles as supporting references;
5. produces a support reply draft.

It does not call a generative LLM and should not be represented as autonomous customer communication.

---

## Technology stack

### Frontend

| Technology      | Purpose                                 |
| --------------- | --------------------------------------- |
| React           | Component-based user interface          |
| TypeScript      | Static type checking                    |
| Vite            | Development server and production build |
| Tailwind CSS    | Utility-first styling                   |
| React Router    | Client-side routing                     |
| TanStack Query  | API caching and request lifecycle       |
| Axios           | HTTP client                             |
| React Hook Form | Form state                              |
| Zod             | Runtime form validation                 |
| Radix UI        | Accessible dialogs                      |
| Sonner          | Toast notifications                     |
| Vitest          | Frontend test runner                    |
| Testing Library | User-focused component tests            |
| MSW             | API mocking                             |

### Backend

| Technology            | Purpose                         |
| --------------------- | ------------------------------- |
| Python                | Backend and NLP implementation  |
| FastAPI               | REST API                        |
| Pydantic              | Request and response validation |
| SQLAlchemy            | ORM and database access         |
| Alembic               | Database migrations             |
| PyMySQL               | MySQL driver                    |
| scikit-learn          | TF-IDF and cosine similarity    |
| Sentence Transformers | Dense text embeddings           |
| Chroma client         | Vector database access          |
| pytest                | Unit and integration testing    |
| Ruff                  | Linting and formatting          |

### Infrastructure

| Technology     | Purpose                               |
| -------------- | ------------------------------------- |
| MySQL          | Application source-of-truth database  |
| Chroma         | Vector index                          |
| Docker         | Container images                      |
| Docker Compose | Local multi-container environment     |
| Nginx          | Static frontend hosting and API proxy |
| GitHub Actions | Continuous integration                |
| Dependabot     | Dependency update pull requests       |

---

## Quick start with Docker

### Prerequisites

Install:

* Git;
* Docker Desktop;
* Docker Compose, included with Docker Desktop.

Clone the repository:

```bash
git clone \
  https://github.com/Lance-Gan/supportiq.git

cd supportiq
```

Create the local environment file:

```bash
cp .env.example .env
```

Open `.env` and replace the example database passwords:

```dotenv
MYSQL_ROOT_PASSWORD=replace_with_a_local_root_password
MYSQL_PASSWORD=replace_with_a_local_application_password
```

Start the full system:

```bash
docker compose up --build -d
```

Check all services:

```bash
docker compose ps -a
```

Expected service state:

```text
mysql           healthy
chroma          running
migrate         Exited (0)
semantic-index  Exited (0)
backend         healthy
frontend        healthy
```

Open:

```text
Application:
http://127.0.0.1:8080

API documentation:
http://127.0.0.1:8080/api/docs
```

Check the API:

```bash
curl --fail \
  http://127.0.0.1:8080/api/health

curl --fail \
  http://127.0.0.1:8080/api/health/database

curl --fail \
  http://127.0.0.1:8080/api/semantic/status
```

View logs:

```bash
docker compose logs -f
```

View one service:

```bash
docker compose logs -f backend
```

Stop the system without deleting data:

```bash
docker compose down
```

Do not add `-v` unless you intentionally want to delete the MySQL and Chroma volumes.

---

## First-run data setup

The Docker startup flow automatically runs database migrations and builds semantic indexes. Sample knowledge articles and tickets are not imported automatically and must be seeded explicitly on the first run.

### Seed knowledge articles

```bash
docker compose run --rm \
  backend \
  python -m scripts.seed_knowledge
```

### Seed sample tickets

```bash
docker compose run --rm \
  backend \
  python -m scripts.seed_tickets
```

### Rebuild semantic indexes

```bash
docker compose run --rm \
  semantic-index
```

Alternatively:

```bash
docker compose run --rm \
  backend \
  python -m scripts.rebuild_semantic_index
```

Check index counts:

```bash
curl --fail \
  http://127.0.0.1:8080/api/semantic/status
```

---

## Local development

Docker is the easiest way to run the complete application. The following setup is useful when actively editing backend or frontend code.

### Start infrastructure

From the project root:

```bash
docker compose up -d \
  mysql \
  chroma
```

### Backend development

```bash
cd backend

source .venv/bin/activate

pip install -r requirements-dev.txt

alembic upgrade head

python -m scripts.seed_knowledge

python -m scripts.rebuild_semantic_index

uvicorn app.main:app --reload
```

Backend:

```text
http://127.0.0.1:8000
```

Swagger UI:

```text
http://127.0.0.1:8000/docs
```

### Frontend development

In a second terminal:

```bash
cd frontend

npm install

npm run dev
```

Frontend:

```text
http://127.0.0.1:5173
```

The frontend local environment should contain:

```dotenv
VITE_API_BASE_URL=http://127.0.0.1:8000
```

### Stop local infrastructure

```bash
cd ..

docker compose stop \
  mysql \
  chroma
```

---

## API overview

The endpoint tables below show the FastAPI route paths. When accessing the application through Docker and Nginx, prefix each endpoint with `/api`.

The complete interactive reference is available from FastAPI Swagger UI.

### Health

| Method | Endpoint           | Purpose                 |
| ------ | ------------------ | ----------------------- |
| `GET`  | `/health`          | API health              |
| `GET`  | `/health/database` | Database connectivity   |
| `GET`  | `/semantic/status` | Chroma and index status |

### Tickets

| Method   | Endpoint                             | Purpose                                  |
| -------- | ------------------------------------ | ---------------------------------------- |
| `POST`   | `/tickets`                           | Create ticket                            |
| `GET`    | `/tickets`                           | List, search, filter, and paginate       |
| `GET`    | `/tickets/{ticket_id}`               | Read ticket                              |
| `PATCH`  | `/tickets/{ticket_id}/status`        | Update status                            |
| `DELETE` | `/tickets/{ticket_id}`               | Delete ticket                            |
| `POST`   | `/tickets/{ticket_id}/analyze`       | Re-run basic classification and priority |
| `POST`   | `/tickets/{ticket_id}/full-analysis` | Execute the full pipeline                |
| `GET`    | `/tickets/{ticket_id}/analysis`      | Read saved full analysis                 |
| `GET`    | `/tickets/{ticket_id}/similar`       | Find similar historical tickets          |

### Knowledge base

| Method | Endpoint                           | Purpose                 |
| ------ | ---------------------------------- | ----------------------- |
| `GET`  | `/knowledge/articles`              | List article summaries  |
| `GET`  | `/knowledge/articles/{article_id}` | Read article content    |
| `POST` | `/tickets/{ticket_id}/retrieve`    | Run knowledge retrieval |
| `GET`  | `/tickets/{ticket_id}/retrievals`  | Read saved retrievals   |

### Semantic index

| Method | Endpoint           | Purpose                           |
| ------ | ------------------ | --------------------------------- |
| `GET`  | `/semantic/status` | Check collections and model state |
| `POST` | `/semantic/index`  | Rebuild vector indexes            |

### Example: create a ticket

```bash
curl \
  --request POST \
  --url http://127.0.0.1:8080/api/tickets \
  --header "Content-Type: application/json" \
  --data '{
    "title": "Charged twice for my subscription",
    "description": "My card was billed two times for the Pro plan this month."
  }'
```

### Example: run full analysis

```bash
curl \
  --request POST \
  --url "http://127.0.0.1:8080/api/tickets/1/full-analysis?top_k=3"
```

Example response shape:

```json
{
  "ticket_id": 1,
  "title": "Charged twice for my subscription",
  "category": "Billing",
  "category_confidence": 0.82,
  "priority": "high",
  "priority_score": 65,
  "missing_information": [
    "The invoice or transaction reference"
  ],
  "completeness_score": 0.75,
  "retrieval_method": "hybrid",
  "retrieved_article_count": 3,
  "related_articles": [
    {
      "article_id": 2,
      "title": "Duplicate Charge Policy",
      "category": "Billing",
      "summary": "How duplicate subscription charges are reviewed.",
      "similarity_score": 0.97,
      "keyword_score": 0.41,
      "semantic_score": 0.86,
      "hybrid_score": 0.97,
      "rank_position": 1
    }
  ],
  "suggested_reply": "Hi, thanks for reaching out...",
  "analysis_version": "rules-hybrid-bge-v2",
  "analyzed_at": "2026-07-27T10:00:00"
}
```

Values above illustrate the response shape and are not benchmark claims.

### Unified error format

```json
{
  "error": {
    "code": "not_found",
    "message": "Ticket not found",
    "request_id": "e8ec4f1a-..."
  }
}
```

Validation errors can additionally contain a `details` array.

---

## Testing and code quality

### Backend

Start the MySQL test database setup required by the project, then run:

```bash
cd backend

source .venv/bin/activate

ruff format --check \
  app \
  tests \
  scripts

ruff check \
  app \
  tests \
  scripts

python -m compileall \
  app \
  scripts

pytest

pytest \
  --cov=app \
  --cov-report=term-missing \
  --cov-report=html

alembic check
```

The HTML coverage report is created in:

```text
backend/htmlcov/index.html
```

### Frontend

```bash
cd frontend

npm run format:check
npm run lint
npm run typecheck
npm run test:run
npm run test:coverage
npm run build
```

The frontend coverage report is created in:

```text
frontend/coverage/index.html
```

### Continuous integration

GitHub Actions runs the backend, frontend, Docker build, and smoke-test checks on pushes and pull requests.

The CI badge at the top of this README shows the current status of the default branch.

---

## Retrieval evaluation

The project includes a small, manually curated evaluation dataset:

```text
sample_data/retrieval_evaluation.json
```

Run:

```bash
cd backend

source .venv/bin/activate

python -m scripts.rebuild_semantic_index

python -m scripts.evaluate_retrieval
```

The evaluation compares:

* TF-IDF retrieval;
* semantic embedding retrieval;
* hybrid retrieval.

Metrics:

* `Hit@1`: whether the expected article is ranked first;
* `MRR`: mean reciprocal rank of the expected article.

| Method   | Hit@1 |   MRR |
| -------- | ----: | ----: |
| TF-IDF   | `0.750` | `0.854` |
| Semantic | `1.000` | `1.000` |
| Hybrid   | `1.000` | `1.000` |

Do not publish invented benchmark values. The included dataset is small and demonstrates evaluation methodology rather than production-level statistical confidence.

---

## Project structure

```text
supportiq/
├── .github/
│   ├── dependabot.yml
│   └── workflows/
│       └── ci.yml
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/
│   │   ├── core/
│   │   ├── db/
│   │   ├── middleware/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   │       └── semantic/
│   ├── migrations/
│   │   └── versions/
│   ├── scripts/
│   ├── tests/
│   │   ├── api/
│   │   └── unit/
│   ├── Dockerfile
│   ├── Makefile
│   ├── alembic.ini
│   ├── pyproject.toml
│   ├── requirements.txt
│   └── requirements-dev.txt
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── api/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── test/
│   │   ├── types/
│   │   └── utils/
│   ├── Dockerfile
│   ├── nginx.conf
│   ├── package.json
│   └── vite.config.ts
├── sample_data/
│   ├── knowledge_base/
│   ├── retrieval_evaluation.json
│   └── tickets.json
├── docs/
│   ├── analysis_pipeline.md
│   ├── api_examples.md
│   ├── architecture.md
│   ├── semantic_search.md
│   ├── screenshots.md
│   └── testing.md
├── screenshots/
├── .dockerignore
├── .env.example
├── .gitignore
├── compose.yaml
└── README.md
```

Your exact filenames may differ slightly. Keep this section aligned with the actual repository.

---

## Configuration

Copy:

```bash
cp .env.example .env
```

Important variables:

| Variable                 | Purpose                    | Typical local value                      |
| ------------------------ | -------------------------- | ---------------------------------------- |
| `APP_ENV`                | Application environment    | `development`                            |
| `APP_DEBUG`              | FastAPI debug mode         | `false`                                  |
| `APP_ROOT_PATH`          | Reverse-proxy prefix       | empty locally, `/api` in Compose         |
| `FRONTEND_ORIGINS`       | CORS origins               | local frontend URLs                      |
| `MYSQL_HOST`             | MySQL host                 | `127.0.0.1` locally, `mysql` in Compose  |
| `MYSQL_PORT`             | MySQL host port            | `3306`                                   |
| `MYSQL_DATABASE`         | Development database       | `supportiq`                              |
| `MYSQL_TEST_DATABASE`    | Test database              | `supportiq_test`                         |
| `CHROMA_HOST`            | Chroma host                | `127.0.0.1` locally, `chroma` in Compose |
| `CHROMA_PORT`            | Chroma port                | `8001` locally, `8000` in Compose        |
| `EMBEDDING_MODEL_NAME`   | Sentence Transformer model | `BAAI/bge-small-en-v1.5`                 |
| `EMBEDDING_DEVICE`       | Inference device           | `cpu`                                    |
| `HYBRID_KEYWORD_WEIGHT`  | Keyword rank weight        | `0.35`                                   |
| `HYBRID_SEMANTIC_WEIGHT` | Semantic rank weight       | `0.65`                                   |
| `HYBRID_RRF_K`           | RRF rank constant          | `60`                                     |

Never commit the real `.env` file.

---

## Observability and error handling

### Request IDs

Every request receives an `X-Request-ID`.

The ID is:

* accepted from the client when provided;
* generated by the backend when missing;
* included in the response;
* written to structured logs;
* included in API error responses.

This makes it possible to correlate browser errors, API responses, and backend log entries.

### Structured logs

Example:

```json
{
  "timestamp": "2026-07-27T10:00:00+00:00",
  "level": "INFO",
  "logger": "supportiq.request",
  "message": "http_request_completed",
  "request_id": "e8ec4f1a-...",
  "method": "GET",
  "path": "/tickets",
  "status_code": 200,
  "duration_ms": 18.42
}
```

### Frontend error states

The frontend contains:

* page-level API errors;
* retry actions;
* a global React error boundary;
* loading skeletons;
* toast feedback;

---

## Security notes

This repository applies basic engineering safeguards:

* secrets are loaded from environment variables;
* `.env` is ignored by Git;
* containers run as non-root users where supported;
* public browser traffic is routed through the Nginx frontend, while backend, MySQL, and Chroma ports are bound to `127.0.0.1` for local development and debugging;
* input is validated with Pydantic and Zod;
* API errors do not expose internal stack traces;
* CI uses temporary test services;
* knowledge and ticket data are fictional.

This project does not currently include:

* authentication;
* authorisation or roles;
* rate limiting;
* CSRF protection for cookie-based authentication;
* production TLS termination;
* secret rotation;
* multi-tenant data isolation;
* external security auditing.

Do not expose the current local Compose stack directly to the public internet.

---

## Known limitations

* The classifier and priority system use manually designed rules.
* The embedding model is English-focused.
* The included knowledge base and ticket dataset are small and fictional.
* The retrieval evaluation dataset is intentionally small.
* The suggested reply is template-based, not generated by an LLM.
* Chroma is deployed as a single local service.
* Vector indexes are rebuilt in batches rather than updated by a durable event queue.
* Similar-ticket quality depends on the amount and quality of resolved historical data.
* No authentication or user account system is included.
* Dashboard metrics may be calculated from a bounded ticket result set depending on the current implementation.

---

## Roadmap

Reasonable future extensions include:

* authentication and role-based access control;
* incremental vector indexing after ticket or article updates;
* multilingual embeddings;
* a cross-encoder reranker;
* analytics endpoints calculated by the backend;
* ticket comments and assignment;
* audit logs;
* model and retrieval experiment tracking;
* a background task queue;
* PostgreSQL and `pgvector`;
* optional LLM generation with citations and strict guardrails.

These are extensions, not requirements for the current portfolio version.

---

## Portfolio talking points

This project demonstrates:

* REST API design with FastAPI;
* relational data modelling and migrations;
* frontend state, forms, and routing;
* explainable rule-based NLP;
* sparse and dense information retrieval;
* vector database integration;
* hybrid ranking with Reciprocal Rank Fusion;
* retrieval evaluation with Hit@1 and MRR;
* automated backend and frontend testing;
* structured logging and request tracing;
* local multi-container deployment;
* continuous integration.

### Example résumé bullets

* Built a full-stack support ticket intelligence platform using FastAPI, SQLAlchemy, MySQL, React, TypeScript, and Tailwind CSS.
* Implemented explainable ticket classification, priority scoring, missing-information detection, and retrieval-grounded reply drafts.
* Developed a hybrid search pipeline combining TF-IDF, BGE dense embeddings, Chroma vector search, and weighted Reciprocal Rank Fusion.
* Added semantic recommendations for similar resolved tickets and evaluated retrieval quality with Hit@1 and MRR.
* Established backend and frontend automated testing with pytest, Vitest, Testing Library, and MSW, integrated through GitHub Actions.
* Containerised MySQL, Chroma, FastAPI, React, and Nginx with Docker Compose for reproducible local execution.

---

## Acknowledgements

* FastAPI for the backend framework.
* React and Vite for the frontend application.
* scikit-learn for TF-IDF retrieval.
* Sentence Transformers and BAAI for dense embeddings.
* Chroma for vector storage and nearest-neighbour search.
* Docker for the reproducible local environment.

---

## Author

**Kaicheng Gan**

* GitHub: [Lance-Gan](https://github.com/Lance-Gan)
* Repository: [SupportIQ](https://github.com/Lance-Gan/supportiq)