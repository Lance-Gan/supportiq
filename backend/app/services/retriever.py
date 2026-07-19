from dataclasses import dataclass
from collections.abc import Sequence

from sklearn.feature_extraction.text import (
    TfidfVectorizer,
)
from sklearn.metrics.pairwise import (
    cosine_similarity,
)

from app.models.knowledge_article import (
    KnowledgeArticle,
)


@dataclass(frozen=True)
class RetrievalCandidate:
    article_id: int
    title: str
    category: str
    summary: str

    similarity_score: float
    rank_position: int


def build_article_document(
    article: KnowledgeArticle,
) -> str:
    return "\n".join(
        [
            article.title,
            article.summary,
            article.category,
            article.content,
        ]
    )


def retrieve_articles_tfidf(
    query: str,
    articles: Sequence[
        KnowledgeArticle
    ],
    top_k: int = 3,
    min_score: float = 0.01,
) -> list[RetrievalCandidate]:
    normalized_query = query.strip()

    if not normalized_query:
        return []

    if not articles:
        return []

    if top_k < 1:
        raise ValueError(
            "top_k must be at least 1."
        )

    documents = [
        build_article_document(article)
        for article in articles
    ]

    vectorizer = TfidfVectorizer(
        lowercase=True,
        stop_words="english",
        ngram_range=(1, 2),
        sublinear_tf=True,
    )

    article_matrix = (
        vectorizer.fit_transform(
            documents
        )
    )

    query_vector = vectorizer.transform(
        [normalized_query]
    )

    similarities = cosine_similarity(
        query_vector,
        article_matrix,
    ).flatten()

    ranked_indexes = (
        similarities
        .argsort()[::-1]
    )

    results: list[
        RetrievalCandidate
    ] = []

    for article_index in ranked_indexes:
        score = float(
            similarities[article_index]
        )

        if score < min_score:
            continue

        article = articles[
            article_index
        ]

        rank_position = (
            len(results) + 1
        )

        results.append(
            RetrievalCandidate(
                article_id=article.id,
                title=article.title,
                category=article.category,
                summary=article.summary,
                similarity_score=round(
                    score,
                    4,
                ),
                rank_position=(
                    rank_position
                ),
            )
        )

        if len(results) >= top_k:
            break

    return results