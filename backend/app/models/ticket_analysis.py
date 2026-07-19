from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    JSON,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    func,
    text,
)
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship,
)

from app.db.base import Base


if TYPE_CHECKING:
    from app.models.ticket import Ticket


class TicketAnalysis(Base):
    __tablename__ = "ticket_analyses"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )

    ticket_id: Mapped[int] = mapped_column(
        ForeignKey(
            "tickets.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        unique=True,
        index=True,
    )

    predicted_category: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    predicted_priority: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    confidence_score: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    priority_score: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    missing_information: Mapped[
        list[str]
    ] = mapped_column(
        JSON,
        nullable=False,
    )

    completeness_score: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    suggested_reply: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    retrieval_method: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="tfidf",
        server_default=text("'tfidf'"),
    )

    retrieved_article_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default=text("0"),
    )

    analysis_version: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="rules-tfidf-v1",
        server_default=text(
            "'rules-tfidf-v1'"
        ),
    )

    analyzed_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    ticket: Mapped["Ticket"] = relationship(
        back_populates="analysis",
    )