from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    JSON,
    DateTime,
    Float,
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
    from app.models.retrieved_article import (
        RetrievedArticle,
    )
    from app.models.ticket_analysis import (
        TicketAnalysis,
    )


class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True,
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    category: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
        index=True,
    )

    category_confidence: Mapped[
        float | None
    ] = mapped_column(
        Float,
        nullable=True,
    )

    priority: Mapped[str | None] = mapped_column(
        String(20),
        nullable=True,
        index=True,
    )

    priority_score: Mapped[
        int | None
    ] = mapped_column(
        Integer,
        nullable=True,
    )

    matched_keywords: Mapped[
        list[str] | None
    ] = mapped_column(
        JSON,
        nullable=True,
    )

    priority_reasons: Mapped[
        list[str] | None
    ] = mapped_column(
        JSON,
        nullable=True,
    )

    analyzed_at: Mapped[
        datetime | None
    ] = mapped_column(
        DateTime,
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="open",
        server_default=text("'open'"),
        index=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
        index=True,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    retrieved_articles: Mapped[
        list["RetrievedArticle"]
    ] = relationship(
        back_populates="ticket",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    analysis: Mapped[
        "TicketAnalysis | None"
    ] = relationship(
        back_populates="ticket",
        cascade="all, delete-orphan",
        passive_deletes=True,
        uselist=False,
    )