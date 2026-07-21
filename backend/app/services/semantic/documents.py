from app.models.knowledge_article import (
    KnowledgeArticle,
)
from app.models.ticket import Ticket


def build_knowledge_document(
    article: KnowledgeArticle,
) -> str:
    return "\n".join(
        [
            f"Title: {article.title}",
            f"Category: {article.category}",
            f"Summary: {article.summary}",
            "",
            article.content,
        ]
    ).strip()


def build_ticket_document(
    ticket: Ticket,
) -> str:
    parts = [
        f"Title: {ticket.title}",
        f"Description: {ticket.description}",
    ]

    if ticket.category:
        parts.append(f"Category: {ticket.category}")

    if ticket.priority:
        parts.append(f"Priority: {ticket.priority}")

    return "\n".join(parts)
