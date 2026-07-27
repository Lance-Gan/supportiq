# SupportIQ API Examples

Docker base URL:

```text
http://127.0.0.1:8080/api
```

Local FastAPI base URL:

```text
http://127.0.0.1:8000
```

## Health

```bash
curl --fail \
  http://127.0.0.1:8080/api/health
```

## Create ticket

```bash
curl \
  --request POST \
  --url http://127.0.0.1:8080/api/tickets \
  --header "Content-Type: application/json" \
  --data '{
    "title": "Charged twice for my subscription",
    "description": "My card was billed twice for the Pro plan this month."
  }'
```

## List tickets

```bash
curl \
  "http://127.0.0.1:8080/api/tickets?page=1&page_size=20&sort_by=created_at&sort_order=desc"
```

## Filter tickets

```bash
curl \
  "http://127.0.0.1:8080/api/tickets?status=open&priority=high"
```

## Read one ticket

```bash
curl \
  http://127.0.0.1:8080/api/tickets/1
```

## Update ticket status

```bash
curl \
  --request PATCH \
  --url http://127.0.0.1:8080/api/tickets/1/status \
  --header "Content-Type: application/json" \
  --data '{
    "status": "in_progress"
  }'
```

## Run full analysis

```bash
curl \
  --request POST \
  --url "http://127.0.0.1:8080/api/tickets/1/full-analysis?top_k=3"
```

## Read saved analysis

```bash
curl \
  http://127.0.0.1:8080/api/tickets/1/analysis
```

## Find similar tickets

```bash
curl \
  "http://127.0.0.1:8080/api/tickets/1/similar?top_k=5&resolved_only=true"
```

## List knowledge articles

```bash
curl \
  http://127.0.0.1:8080/api/knowledge/articles
```

## View article content

```bash
curl \
  http://127.0.0.1:8080/api/knowledge/articles/1
```

## Semantic status

```bash
curl \
  http://127.0.0.1:8080/api/semantic/status
```

## Rebuild semantic index

```bash
curl \
  --request POST \
  http://127.0.0.1:8080/api/semantic/index
```

## Swagger UI

```text
http://127.0.0.1:8080/api/docs
```