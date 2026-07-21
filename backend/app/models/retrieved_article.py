from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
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
    from app.models.knowledge_article import (
        KnowledgeArticle,
    )
    from app.models.ticket import Ticket


class RetrievedArticle(Base):
    __tablename__ = "retrieved_articles"

    __table_args__ = (
        UniqueConstraint(
            "ticket_id",
            "article_id",
            "retrieval_method",
            name=("uq_retrieved_articles_ticket_article_method"),
        ),
    )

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
        index=True,
    )

    article_id: Mapped[int] = mapped_column(
        ForeignKey(
            "knowledge_articles.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    retrieval_method: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="tfidf",
        server_default=text("'tfidf'"),
        index=True,
    )

    similarity_score: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    keyword_score: Mapped[
        float | None
    ] = mapped_column(
        Float,
        nullable=True,
    )

    semantic_score: Mapped[
        float | None
    ] = mapped_column(
        Float,
        nullable=True,
    )

    hybrid_score: Mapped[
        float | None
    ] = mapped_column(
        Float,
        nullable=True,
    )

    rank_position: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    query_text: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
    )

    ticket: Mapped["Ticket"] = relationship(
        back_populates="retrieved_articles",
    )

    article: Mapped["KnowledgeArticle"] = relationship(
        back_populates="retrievals",
    )
