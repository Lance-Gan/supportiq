import argparse

from sqlalchemy import delete, func, select

from app.db.session import SessionLocal
from app.models.ticket import Ticket
from app.services.analyzer import (
    analyze_ticket_text,
)


SAMPLE_TICKETS = [
    {
        "title": "Charged twice for subscription",
        "description": (
            "I upgraded to the Pro plan and was "
            "charged twice this month."
        ),
        "status": "open",
    },
    {
        "title": "Password reset email not received",
        "description": (
            "I requested a password reset but "
            "no verification email arrived."
        ),
        "status": "open",
    },
    {
        "title": "App crashes when uploading PDF",
        "description": (
            "The desktop app crashes whenever "
            "I upload a PDF document."
        ),
        "status": "in_progress",
    },
    {
        "title": "Feature request for dark mode",
        "description": (
            "I would like dark mode support "
            "in the desktop application."
        ),
        "status": "open",
    },
    {
        "title": "Suspicious login detected",
        "description": (
            "I noticed a suspicious login and "
            "think my account may have been hacked."
        ),
        "status": "open",
    },
    {
        "title": "Cancel my subscription",
        "description": (
            "Please help me cancel my subscription "
            "before the next renewal."
        ),
        "status": "resolved",
    },
    {
        "title": "Unable to export notes",
        "description": (
            "The export button does not create "
            "a downloadable file."
        ),
        "status": "in_progress",
    },
    {
        "title": "Invoice missing from account",
        "description": (
            "I completed my payment but cannot "
            "find the invoice in billing."
        ),
        "status": "resolved",
    },
    {
        "title": "Notes sync is very slow",
        "description": (
            "Sync between my laptop and phone "
            "has become extremely slow."
        ),
        "status": "open",
    },
    {
        "title": "Account locked after login attempts",
        "description": (
            "My account is locked and I cannot "
            "login after several attempts."
        ),
        "status": "open",
    },
    {
        "title": "Notes deleted unexpectedly",
        "description": (
            "Several important notes disappeared "
            "and I may have suffered data loss."
        ),
        "status": "open",
    },
    {
        "title": "Refund has not arrived",
        "description": (
            "My refund was approved but has not "
            "appeared on my credit card."
        ),
        "status": "resolved",
    },
    {
        "title": "Add team permission controls",
        "description": (
            "Feature request: please add detailed "
            "team member permission settings."
        ),
        "status": "open",
    },
    {
        "title": "Mobile app freezes on startup",
        "description": (
            "The mobile application freezes "
            "every time I open it."
        ),
        "status": "in_progress",
    },
    {
        "title": "Subscription payment failed",
        "description": (
            "My payment failed and I cannot "
            "renew my subscription."
        ),
        "status": "open",
    },
    {
        "title": "Cannot verify email address",
        "description": (
            "The verification email link is "
            "not working for my account."
        ),
        "status": "open",
    },
    {
        "title": "Duplicate notes after sync",
        "description": (
            "Sync created duplicate notes on "
            "multiple devices."
        ),
        "status": "closed",
    },
    {
        "title": "Request API integration",
        "description": (
            "I would like support for an API "
            "integration with our internal tools."
        ),
        "status": "open",
    },
    {
        "title": "Unauthorized account access",
        "description": (
            "There was unauthorized access to "
            "my account and private notes."
        ),
        "status": "open",
    },
    {
        "title": "Question about pricing plans",
        "description": (
            "What is the difference between the "
            "Basic and Pro pricing plans?"
        ),
        "status": "closed",
    },
]


def seed_tickets(clear_existing: bool) -> None:
    db = SessionLocal()

    try:
        if clear_existing:
            db.execute(
                delete(Ticket)
            )
            db.commit()

            print(
                "Existing tickets deleted."
            )

        existing_count = db.scalar(
            select(
                func.count(Ticket.id)
            )
        ) or 0

        if existing_count > 0:
            print(
                f"Database already contains "
                f"{existing_count} tickets."
            )
            print(
                "Run with --clear to replace them."
            )
            return

        for item in SAMPLE_TICKETS:
            analysis = analyze_ticket_text(
                title=item["title"],
                description=item["description"],
            )

            ticket = Ticket(
                title=item["title"],
                description=item["description"],
                status=item["status"],
                category=analysis.category,
                category_confidence=(
                    analysis.category_confidence
                ),
                priority=analysis.priority,
                priority_score=(
                    analysis.priority_score
                ),
                matched_keywords=(
                    analysis.matched_keywords
                ),
                priority_reasons=(
                    analysis.priority_reasons
                ),
            )

            db.add(ticket)

        db.commit()

        print(
            f"Inserted "
            f"{len(SAMPLE_TICKETS)} tickets."
        )

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Insert sample SupportIQ tickets"
        )
    )

    parser.add_argument(
        "--clear",
        action="store_true",
        help=(
            "Delete existing tickets before "
            "inserting sample data"
        ),
    )

    arguments = parser.parse_args()

    seed_tickets(
        clear_existing=arguments.clear,
    )


if __name__ == "__main__":
    main()