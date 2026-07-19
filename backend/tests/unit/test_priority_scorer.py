from app.services.priority_scorer import (
    score_priority,
)


def test_duplicate_charge_has_high_priority() -> None:
    result = score_priority(
        title="Charged twice",
        description=("My credit card was charged twice."),
        category="Billing",
    )

    assert result.priority == "high"
    assert result.score >= 45


def test_security_breach_has_urgent_priority() -> None:
    result = score_priority(
        title="Security breach",
        description=("My account was hacked and there may be a data leak."),
        category="Security",
    )

    assert result.priority == "urgent"
    assert result.score >= 70


def test_feature_request_has_low_priority() -> None:
    result = score_priority(
        title="Feature request",
        description=("This is a minor suggestion for dark mode."),
        category="Feature Request",
    )

    assert result.priority == "low"
    assert result.score < 20
