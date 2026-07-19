from app.services.classifier import (
    classify_ticket,
)


def test_classifies_duplicate_charge_as_billing() -> None:
    result = classify_ticket(
        title=("Charged twice for subscription"),
        description=("My credit card was charged twice this month."),
    )

    assert result.category == "Billing"
    assert result.confidence > 0.5
    assert "charged twice" in result.matched_keywords


def test_classifies_suspicious_login_as_security() -> None:
    result = classify_ticket(
        title="Suspicious login detected",
        description=("My account may have been hacked after an unauthorized login."),
    )

    assert result.category == "Security"
    assert result.confidence > 0.5


def test_uses_general_question_when_no_keyword_matches() -> None:
    result = classify_ticket(
        title="Hello",
        description=("I have a general question about CloudNote."),
    )

    assert result.category == "General Question"
