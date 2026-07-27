# SupportIQ Architecture

## Overview

SupportIQ is a local multi-container application.

The browser communicates with Nginx.
Nginx serves the React application and proxies `/api` requests to FastAPI.

FastAPI stores application data in MySQL and uses Chroma as a derived vector index.

## Application architecture

```mermaid
flowchart LR
    U[Browser] --> N[React + Nginx]
    N -->|/api| A[FastAPI]

    A --> T[Ticket service]
    A --> K[Knowledge service]
    A --> S[Semantic service]

    T --> M[(MySQL)]
    K --> M

    S --> F[TF-IDF]
    S --> E[BGE Embeddings]
    E --> C[(Chroma)]

    F --> R[Weighted RRF]
    C --> R

    R --> P[Analysis pipeline]
    T --> P
    K --> P

    P --> M
```

## Startup order

```mermaid
flowchart TD
    DB[MySQL healthy] --> MIG[Alembic migration]
    CH[Chroma started] --> IDX[Semantic index job]
    MIG --> IDX
    IDX --> API[FastAPI healthy]
    API --> WEB[React + Nginx]
```

## Source of truth

MySQL is the source of truth for:

- tickets;
- knowledge articles;
- retrieved article records;
- saved ticket analyses.

Chroma stores derived embeddings and can be rebuilt from MySQL.

## Failure behaviour

If Chroma is unavailable during full analysis, SupportIQ falls back to TF-IDF retrieval.

The retrieval method is recorded as:

- `hybrid`;
- `tfidf_fallback`;
- `tfidf`.

GitHub 支持 Mermaid 代码块，所以这个图可以直接显示在仓库文档中。