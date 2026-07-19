from app.services.missing_information import (
    detect_missing_information,
)


def test_incomplete_billing_ticket_reports_missing_information() -> None:
    result = detect_missing_information(
        title="Charged twice",
        description=("I was charged twice."),
        category="Billing",
    )

    assert len(result.items) == 4
    assert result.completeness_score == 0.0


def test_complete_billing_ticket_has_full_score() -> None:
    result = detect_missing_information(
        title="Duplicate card payment",
        description=(
            "Invoice number INV-1002 "
            "was charged on Friday for "
            "AUD 19 using my credit card "
            "ending in 1234."
        ),
        category="Billing",
    )

    assert result.items == []
    assert result.completeness_score == 1.0
