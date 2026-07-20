from fastapi.testclient import (
    TestClient,
)
from sqlalchemy.orm import Session

from app.models.knowledge_article import (
    KnowledgeArticle,
)


def create_test_article(
    db_session: Session,
) -> KnowledgeArticle:
    article = KnowledgeArticle(
        slug="password-reset-detail-test",
        title=(
            "Password Reset "
            "Detail Test"
        ),
        summary=(
            "Troubleshoot a missing "
            "password reset email."
        ),
        content=(
            "# Password Reset\n\n"
            "1. Open the sign-in page.\n"
            "2. Select Forgot password.\n"
            "3. Check the spam folder.\n"
        ),
        category="Account",
        source_file=(
            "password_reset_detail_test.md"
        ),
        is_active=True,
    )

    db_session.add(article)
    db_session.commit()
    db_session.refresh(article)

    return article


def test_knowledge_list_excludes_content(
    client: TestClient,
    db_session: Session,
) -> None:
    create_test_article(
        db_session
    )

    response = client.get(
        "/knowledge/articles"
    )

    assert response.status_code == 200

    body = response.json()

    assert len(body) == 1
    assert (
        body[0]["title"]
        == "Password Reset Detail Test"
    )

    assert "content" not in body[0]


def test_knowledge_detail_includes_content(
    client: TestClient,
    db_session: Session,
) -> None:
    article = create_test_article(
        db_session
    )

    response = client.get(
        f"/knowledge/articles/{article.id}"
    )

    assert response.status_code == 200

    body = response.json()

    assert body["id"] == article.id

    assert (
        "Open the sign-in page."
        in body["content"]
    )


def test_missing_knowledge_article_returns_404(
    client: TestClient,
) -> None:
    response = client.get(
        "/knowledge/articles/999999",
        headers={
            "X-Request-ID": (
                "pytest-missing-article"
            )
        },
    )

    assert response.status_code == 404

    assert response.json() == {
        "error": {
            "code": "not_found",
            "message": (
                "Knowledge article "
                "not found"
            ),
            "request_id": (
                "pytest-missing-article"
            ),
        }
    }