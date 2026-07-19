from app.models.knowledge_article import (
    KnowledgeArticle,
)
from app.services.response_generator import (
    extract_action_steps,
    generate_suggested_reply,
)


def create_password_article() -> KnowledgeArticle:
    return KnowledgeArticle(
        id=1,
        slug="password-reset",
        title=("Password Reset and Missing Email"),
        summary=("Reset password and troubleshoot missing email."),
        content=(
            "# Password Reset\n\n"
            "1. Open the sign-in page.\n"
            "2. Select **Forgot password**.\n"
            "3. Check the spam folder.\n"
        ),
        category="Account",
        source_file="password_reset.md",
        is_active=True,
    )


def test_extracts_numbered_markdown_steps() -> None:
    article = create_password_article()

    steps = extract_action_steps(
        article.content,
        maximum_steps=3,
    )

    assert steps == [
        "Open the sign-in page.",
        "Select Forgot password.",
        "Check the spam folder.",
    ]


def test_generated_reply_contains_steps_and_missing_information() -> None:
    article = create_password_article()

    reply = generate_suggested_reply(
        category="Account",
        priority="medium",
        articles=[article],
        missing_information=[("The email address associated with the account")],
    )

    assert "Open the sign-in page." in reply

    assert "The email address associated with the account" in reply

    assert article.title in reply
