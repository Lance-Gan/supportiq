from fastapi.testclient import (
    TestClient,
)
from pytest import MonkeyPatch, approx
from sqlalchemy import (
    func,
    select,
)
from sqlalchemy.orm import Session

from app.models.knowledge_article import (
    KnowledgeArticle,
)
from app.models.ticket_analysis import (
    TicketAnalysis,
)
from app.services.semantic.hybrid import (
    HybridArticleCandidate,
    HybridRetrievalResult,
)


def seed_account_knowledge(
    db_session: Session,
) -> None:
    articles = [
        KnowledgeArticle(
            slug="password-reset-test",
            title=("Password Reset and Missing Email"),
            summary=("Reset passwords and troubleshoot missing email."),
            content=(
                "# Password Reset\n\n"
                "1. Open the sign-in page.\n"
                "2. Select **Forgot password**.\n"
                "3. Check the spam folder.\n"
            ),
            category="Account",
            source_file=("password_reset_test.md"),
            is_active=True,
        ),
        KnowledgeArticle(
            slug="email-delivery-test",
            title=("Email Delivery Troubleshooting"),
            summary=("Troubleshoot blocked or delayed account emails."),
            content=(
                "# Email Delivery\n\n"
                "1. Confirm the email address.\n"
                "2. Check the junk folder.\n"
            ),
            category="Account",
            source_file=("email_delivery_test.md"),
            is_active=True,
        ),
    ]

    db_session.add_all(articles)

    db_session.commit()


def create_password_ticket(
    client: TestClient,
) -> int:
    response = client.post(
        "/tickets",
        json={
            "title": ("Password reset email not received"),
            "description": ("I requested a password reset but no email arrived."),
        },
    )

    assert response.status_code == 201

    return response.json()["id"]


def test_full_analysis_creates_saved_result(
    client: TestClient,
    db_session: Session,
    monkeypatch: MonkeyPatch,
) -> None:
    seed_account_knowledge(db_session)

    ticket_id = create_password_ticket(client)

    monkeypatch.setattr(
        ("app.services.analysis_pipeline.retrieve_articles_hybrid"),
        fake_hybrid_retrieval,
    )

    response = client.post(f"/tickets/{ticket_id}/full-analysis")

    assert response.status_code == 200

    body = response.json()

    assert body["retrieval_method"] == "hybrid"

    assert len(body["related_articles"]) == 1

    related_article = body["related_articles"][0]

    assert related_article["keyword_score"] == approx(0.50)
    assert related_article["semantic_score"] == approx(0.90)
    assert related_article["hybrid_score"] == approx(0.95)

    assert body["ticket_id"] == ticket_id
    assert body["category"] == "Account"

    assert body["retrieval_method"] == "hybrid"

    assert body["retrieved_article_count"] >= 1

    assert "Password Reset" in body["related_articles"][0]["title"]

    assert "Hi, thanks for reaching out." in body["suggested_reply"]

    count_statement = select(func.count(TicketAnalysis.id)).where(
        TicketAnalysis.ticket_id == ticket_id
    )

    analysis_count = db_session.scalar(count_statement)

    assert analysis_count == 1


def test_repeated_full_analysis_updates_same_record(
    client: TestClient,
    db_session: Session,
) -> None:
    seed_account_knowledge(db_session)

    ticket_id = create_password_ticket(client)

    first_response = client.post(f"/tickets/{ticket_id}/full-analysis")

    second_response = client.post(f"/tickets/{ticket_id}/full-analysis")

    assert first_response.status_code == 200

    assert second_response.status_code == 200

    count_statement = select(func.count(TicketAnalysis.id)).where(
        TicketAnalysis.ticket_id == ticket_id
    )

    analysis_count = db_session.scalar(count_statement)

    assert analysis_count == 1

    saved_response = client.get(f"/tickets/{ticket_id}/analysis")

    assert saved_response.status_code == 200

    assert saved_response.json()["ticket_id"] == ticket_id


def test_empty_knowledge_base_returns_conflict(
    client: TestClient,
) -> None:
    ticket_id = create_password_ticket(client)

    response = client.post(
        (f"/tickets/{ticket_id}/full-analysis"),
        headers={"X-Request-ID": ("pytest-empty-knowledge")},
    )

    assert response.status_code == 409

    assert response.json() == {
        "error": {
            "code": ("knowledge_base_empty"),
            "message": ("Knowledge base is empty."),
            "request_id": ("pytest-empty-knowledge"),
        }
    }


def fake_hybrid_retrieval(
    *,
    query,
    articles,
    top_k,
    min_keyword_score,
):
    article = articles[0]

    return HybridRetrievalResult(
        method="hybrid",
        candidates=[
            HybridArticleCandidate(
                article_id=article.id,
                title=article.title,
                category=article.category,
                summary=article.summary,
                similarity_score=0.95,
                keyword_score=0.50,
                semantic_score=0.90,
                hybrid_score=0.95,
                rank_position=1,
            )
        ],
    )
