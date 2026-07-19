from dataclasses import dataclass
from datetime import UTC, datetime

from app.models.ticket import Ticket
from app.services.classifier import (
    classify_ticket,
)
from app.services.priority_scorer import (
    score_priority,
)


@dataclass(frozen=True)
class TicketAnalysisResult:
    category: str
    category_confidence: float
    matched_keywords: list[str]

    priority: str
    priority_score: int
    priority_reasons: list[str]


def analyze_ticket_text(
    title: str,
    description: str,
) -> TicketAnalysisResult:
    classification = classify_ticket(
        title=title,
        description=description,
    )

    priority = score_priority(
        title=title,
        description=description,
        category=classification.category,
    )

    return TicketAnalysisResult(
        category=classification.category,
        category_confidence=(
            classification.confidence
        ),
        matched_keywords=(
            classification.matched_keywords
        ),
        priority=priority.priority,
        priority_score=priority.score,
        priority_reasons=priority.reasons,
    )


def apply_analysis_to_ticket(
    ticket: Ticket,
    analysis: TicketAnalysisResult,
) -> None:
    ticket.category = analysis.category
    ticket.category_confidence = (
        analysis.category_confidence
    )

    ticket.priority = analysis.priority
    ticket.priority_score = (
        analysis.priority_score
    )

    ticket.matched_keywords = (
        analysis.matched_keywords
    )

    ticket.priority_reasons = (
        analysis.priority_reasons
    )

    ticket.analyzed_at = datetime.now(
        UTC
    ).replace(
        tzinfo=None
    )