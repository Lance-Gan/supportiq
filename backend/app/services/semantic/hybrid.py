import logging
from dataclasses import dataclass

from app.core.config import settings
from app.models.knowledge_article import (
    KnowledgeArticle,
)
from app.services.retriever import (
    retrieve_articles_tfidf,
)
from app.services.semantic.retriever import (
    retrieve_articles_semantic,
)

logger = logging.getLogger("supportiq.semantic")


@dataclass(frozen=True)
class HybridArticleCandidate:
    article_id: int
    title: str
    category: str
    summary: str

    similarity_score: float
    keyword_score: float | None
    semantic_score: float | None
    hybrid_score: float

    rank_position: int


@dataclass(frozen=True)
class HybridRetrievalResult:
    method: str

    candidates: list[HybridArticleCandidate]


def fuse_rankings(
    *,
    articles: list[KnowledgeArticle],
    keyword_results,
    semantic_results,
    top_k: int,
) -> list[HybridArticleCandidate]:
    article_by_id = {article.id: article for article in articles}

    scores: dict[
        int,
        dict[str, float | None],
    ] = {}

    rrf_k = settings.hybrid_rrf_k

    for candidate in keyword_results:
        values = scores.setdefault(
            candidate.article_id,
            {
                "rrf": 0.0,
                "keyword": None,
                "semantic": None,
            },
        )

        values["rrf"] = float(values["rrf"]) + settings.hybrid_keyword_weight / (
            rrf_k + candidate.rank_position
        )

        values["keyword"] = candidate.similarity_score

    for candidate in semantic_results:
        values = scores.setdefault(
            candidate.article_id,
            {
                "rrf": 0.0,
                "keyword": None,
                "semantic": None,
            },
        )

        values["rrf"] = float(values["rrf"]) + settings.hybrid_semantic_weight / (
            rrf_k + candidate.rank_position
        )

        values["semantic"] = candidate.similarity_score

    maximum_rrf = (settings.hybrid_keyword_weight + settings.hybrid_semantic_weight) / (
        rrf_k + 1
    )

    ranked = sorted(
        scores.items(),
        key=lambda item: float(item[1]["rrf"]),
        reverse=True,
    )

    results: list[HybridArticleCandidate] = []

    for article_id, values in ranked:
        article = article_by_id.get(article_id)

        if article is None:
            continue

        hybrid_score = round(
            min(
                1.0,
                float(values["rrf"]) / maximum_rrf,
            ),
            4,
        )

        results.append(
            HybridArticleCandidate(
                article_id=article.id,
                title=article.title,
                category=article.category,
                summary=article.summary,
                similarity_score=(hybrid_score),
                keyword_score=(values["keyword"]),
                semantic_score=(values["semantic"]),
                hybrid_score=(hybrid_score),
                rank_position=(len(results) + 1),
            )
        )

        if len(results) >= top_k:
            break

    return results


def convert_keyword_fallback(
    *,
    articles: list[KnowledgeArticle],
    keyword_results,
    top_k: int,
) -> list[HybridArticleCandidate]:
    article_by_id = {article.id: article for article in articles}

    results: list[HybridArticleCandidate] = []

    for candidate in keyword_results[:top_k]:
        article = article_by_id[candidate.article_id]

        results.append(
            HybridArticleCandidate(
                article_id=article.id,
                title=article.title,
                category=article.category,
                summary=article.summary,
                similarity_score=(candidate.similarity_score),
                keyword_score=(candidate.similarity_score),
                semantic_score=None,
                hybrid_score=(candidate.similarity_score),
                rank_position=(candidate.rank_position),
            )
        )

    return results


def retrieve_articles_hybrid(
    *,
    query: str,
    articles: list[KnowledgeArticle],
    top_k: int = 3,
    min_keyword_score: float = 0.01,
) -> HybridRetrievalResult:
    candidate_count = max(
        settings.semantic_candidate_count,
        top_k,
    )

    keyword_results = retrieve_articles_tfidf(
        query=query,
        articles=articles,
        top_k=candidate_count,
        min_score=(min_keyword_score),
    )

    try:
        semantic_results = retrieve_articles_semantic(
            query=query,
            top_k=candidate_count,
        )

    except Exception:
        logger.exception("semantic_retrieval_failed")

        fallback = convert_keyword_fallback(
            articles=articles,
            keyword_results=(keyword_results),
            top_k=top_k,
        )

        return HybridRetrievalResult(
            method="tfidf_fallback",
            candidates=fallback,
        )

    candidates = fuse_rankings(
        articles=articles,
        keyword_results=(keyword_results),
        semantic_results=(semantic_results),
        top_k=top_k,
    )

    return HybridRetrievalResult(
        method="hybrid",
        candidates=candidates,
    )
