from app.models.knowledge_article import (
    KnowledgeArticle,
)
from app.services.retriever import (
    RetrievalCandidate,
)
from app.services.semantic.hybrid import (
    fuse_rankings,
)
from app.services.semantic.retriever import (
    SemanticArticleCandidate,
)


def article(
    article_id: int,
    title: str,
) -> KnowledgeArticle:
    return KnowledgeArticle(
        id=article_id,
        slug=f"article-{article_id}",
        title=title,
        summary=f"Summary {article_id}",
        content=f"Content {article_id}",
        category="Billing",
        source_file=(f"article_{article_id}.md"),
        is_active=True,
    )


def test_hybrid_ranking_rewards_results_found_by_both_methods() -> None:
    articles = [
        article(1, "Duplicate charge"),
        article(2, "Refund policy"),
        article(3, "Password reset"),
    ]

    keyword_results = [
        RetrievalCandidate(
            article_id=1,
            title="Duplicate charge",
            category="Billing",
            summary="Summary 1",
            similarity_score=0.45,
            rank_position=1,
        ),
        RetrievalCandidate(
            article_id=2,
            title="Refund policy",
            category="Billing",
            summary="Summary 2",
            similarity_score=0.31,
            rank_position=2,
        ),
    ]

    semantic_results = [
        SemanticArticleCandidate(
            article_id=1,
            title="Duplicate charge",
            category="Billing",
            similarity_score=0.88,
            rank_position=1,
        ),
        SemanticArticleCandidate(
            article_id=3,
            title="Password reset",
            category="Account",
            similarity_score=0.70,
            rank_position=2,
        ),
    ]

    results = fuse_rankings(
        articles=articles,
        keyword_results=(keyword_results),
        semantic_results=(semantic_results),
        top_k=3,
    )

    assert results[0].article_id == 1
    assert results[0].keyword_score == 0.45
    assert results[0].semantic_score == 0.88
    assert results[0].hybrid_score > results[1].hybrid_score
