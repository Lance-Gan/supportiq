# SupportIQ Demo Script

## 1. Introduce the project

SupportIQ is a full-stack AI support ticket intelligence platform.

It classifies tickets, scores priority, detects missing information, retrieves knowledge articles, finds similar resolved tickets, and creates a retrieval-grounded reply draft.

## 2. Dashboard

Show ticket totals, status distribution, priority distribution, and categories.

## 3. Create a ticket

Create:

```text
Title:
Money taken from my card twice

Description:
My Pro subscription appears to have charged my card two times this month.
```

Explain that the wording is intentionally different from the knowledge article title.

## 4. Ticket analysis

Open the new ticket and run Full Analysis.

Show:

- Billing classification;
- confidence;
- priority and reasons;
- missing information;
- completeness score.

## 5. Hybrid retrieval

Show:

- keyword score;
- semantic score;
- hybrid score;
- retrieval method;
- analysis version.

Explain that TF-IDF handles exact terms while embeddings capture semantic similarity.

## 6. Suggested reply

Explain that the reply is grounded in retrieved knowledge and remains a draft for human review.

## 7. Similar tickets

Show similar resolved cases and explain the separate ticket vector collection.

## 8. Knowledge base

Open the knowledge list and view a full article in the accessible dialog.

## 9. Engineering quality

Show:

- FastAPI Swagger;
- pytest;
- Vitest;
- GitHub Actions;
- Docker Compose services;
- structured request logs.

## 10. Limitations

State clearly:

- no authentication;
- fictional dataset;
- small evaluation set;
- English-focused embeddings;
- template-based reply generation;
- local single-node Chroma.