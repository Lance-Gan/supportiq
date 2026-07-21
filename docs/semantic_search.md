# Semantic Search Design

## Components

- Sentence Transformers
- BAAI/bge-small-en-v1.5
- Chroma Server
- TF-IDF
- Reciprocal Rank Fusion

## Collections

### supportiq_knowledge_v1

Stores embeddings for active knowledge articles.

### supportiq_tickets_v1

Stores embeddings for historical tickets.

## Hybrid retrieval

Keyword and semantic candidates are generated independently.
Rankings are combined with weighted Reciprocal Rank Fusion.

## Failure behaviour

If Chroma is unavailable, full analysis falls back to TF-IDF.

## Evaluation

The evaluation dataset reports:

- Hit@1
- Mean Reciprocal Rank
- TF-IDF results
- Semantic results
- Hybrid results

## Limitations

- English-only embedding model
- Small manually created evaluation set
- No cross-encoder reranker
- No durable background queue
- Chroma authentication is not configured for public deployment