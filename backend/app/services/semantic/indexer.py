from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.knowledge_article import (
    KnowledgeArticle,
)
from app.models.ticket import Ticket
from app.services.semantic.chroma_store import (
    get_knowledge_collection,
    get_ticket_collection,
    wait_for_chroma,
)
from app.services.semantic.documents import (
    build_knowledge_document,
    build_ticket_document,
)
from app.services.semantic.embedding import (
    get_embedding_service,
)


@dataclass(frozen=True)
class IndexResult:
    knowledge_count: int
    ticket_count: int


def remove_stale_ids(
    collection,
    current_ids: set[str],
) -> None:
    existing = collection.get()

    existing_ids = set(existing.get("ids", []))

    stale_ids = list(existing_ids - current_ids)

    if stale_ids:
        collection.delete(ids=stale_ids)


def index_knowledge_articles(
    db: Session,
) -> int:
    articles = list(
        db.scalars(
            select(KnowledgeArticle)
            .where(KnowledgeArticle.is_active.is_(True))
            .order_by(KnowledgeArticle.id.asc())
        ).all()
    )

    collection = get_knowledge_collection()

    if not articles:
        remove_stale_ids(
            collection=collection,
            current_ids=set(),
        )
        return 0

    documents = [build_knowledge_document(article) for article in articles]

    embeddings = get_embedding_service().encode_documents(documents)

    ids = [f"knowledge:{article.id}" for article in articles]

    metadatas = [
        {
            "article_id": article.id,
            "slug": article.slug,
            "title": article.title,
            "category": article.category,
            "is_active": article.is_active,
            "updated_at": (article.updated_at.isoformat()),
        }
        for article in articles
    ]

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    remove_stale_ids(
        collection=collection,
        current_ids=set(ids),
    )

    return len(articles)


def index_tickets(
    db: Session,
) -> int:
    tickets = list(db.scalars(select(Ticket).order_by(Ticket.id.asc())).all())

    collection = get_ticket_collection()

    if not tickets:
        remove_stale_ids(
            collection=collection,
            current_ids=set(),
        )
        return 0

    documents = [build_ticket_document(ticket) for ticket in tickets]

    embeddings = get_embedding_service().encode_documents(documents)

    ids = [f"ticket:{ticket.id}" for ticket in tickets]

    metadatas = [
        {
            "ticket_id": ticket.id,
            "title": ticket.title,
            "status": ticket.status,
            "category": (ticket.category or ""),
            "priority": (ticket.priority or ""),
            "updated_at": (ticket.updated_at.isoformat()),
        }
        for ticket in tickets
    ]

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    remove_stale_ids(
        collection=collection,
        current_ids=set(ids),
    )

    return len(tickets)


def index_all(
    db: Session,
) -> IndexResult:
    wait_for_chroma()

    knowledge_count = index_knowledge_articles(db)

    ticket_count = index_tickets(db)

    return IndexResult(
        knowledge_count=knowledge_count,
        ticket_count=ticket_count,
    )
