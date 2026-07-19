from app.models.knowledge_article import (
    KnowledgeArticle,
)
from app.services.retriever import (
    retrieve_articles_tfidf,
)


def create_article(
    *,
    article_id: int,
    slug: str,
    title: str,
    summary: str,
    content: str,
    category: str,
) -> KnowledgeArticle:
    return KnowledgeArticle(
        id=article_id,
        slug=slug,
        title=title,
        summary=summary,
        content=content,
        category=category,
        source_file=f"{slug}.md",
        is_active=True,
    )


def test_password_query_ranks_password_article_first() -> None:
    articles = [
        create_article(
            article_id=1,
            slug="password-reset",
            title="Password Reset",
            summary=("Reset a password and receive the reset email."),
            content=("Use the password reset page and check spam mail."),
            category="Account",
        ),
        create_article(
            article_id=2,
            slug="refund-policy",
            title="Refund Policy",
            summary=("Refund processing and card payments."),
            content=("Approved refunds may take several business days."),
            category="Billing",
        ),
    ]

    results = retrieve_articles_tfidf(
        query=("I cannot receive my password reset email."),
        articles=articles,
        top_k=2,
        min_score=0.0,
    )

    assert len(results) == 2
    assert results[0].article_id == 1
    assert results[0].similarity_score > results[1].similarity_score


def test_blank_query_returns_no_results() -> None:
    article = create_article(
        article_id=1,
        slug="password-reset",
        title="Password Reset",
        summary="Reset password help.",
        content="Password reset steps.",
        category="Account",
    )

    results = retrieve_articles_tfidf(
        query="   ",
        articles=[article],
    )

    assert results == []
