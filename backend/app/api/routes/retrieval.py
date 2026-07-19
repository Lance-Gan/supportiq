from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
)
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.knowledge_article import (
    KnowledgeArticle,
)
from app.models.retrieved_article import (
    RetrievedArticle,
)
from app.models.ticket import Ticket
from app.schemas.knowledge import (
    RetrievalResultResponse,
    TicketRetrievalResponse,
)
from app.services.retriever import (
    retrieve_articles_tfidf,
)


router = APIRouter(
    prefix="/tickets",
    tags=["Knowledge Retrieval"],
)


def build_query_text(
    ticket: Ticket,
) -> str:
    return (
        f"{ticket.title}\n"
        f"{ticket.description}"
    )


@router.post(
    "/{ticket_id}/retrieve",
    response_model=TicketRetrievalResponse,
)
def retrieve_for_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    top_k: Annotated[
        int,
        Query(ge=1, le=10),
    ] = 3,
    min_score: Annotated[
        float,
        Query(ge=0.0, le=1.0),
    ] = 0.01,
) -> TicketRetrievalResponse:
    ticket = db.get(
        Ticket,
        ticket_id,
    )

    if ticket is None:
        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
            ),
            detail="Ticket not found",
        )

    article_statement = (
        select(KnowledgeArticle)
        .where(
            KnowledgeArticle.is_active.is_(
                True
            )
        )
        .order_by(
            KnowledgeArticle.id.asc()
        )
    )

    articles = list(
        db.scalars(
            article_statement
        ).all()
    )

    if not articles:
        raise HTTPException(
            status_code=(
                status.HTTP_409_CONFLICT
            ),
            detail=(
                "Knowledge base is empty. "
                "Import knowledge articles "
                "before retrieving."
            ),
        )

    query_text = build_query_text(
        ticket
    )

    candidates = (
        retrieve_articles_tfidf(
            query=query_text,
            articles=articles,
            top_k=top_k,
            min_score=min_score,
        )
    )

    db.execute(
        delete(RetrievedArticle).where(
            RetrievedArticle.ticket_id
            == ticket.id,
            RetrievedArticle.retrieval_method
            == "tfidf",
        )
    )

    for candidate in candidates:
        retrieval = RetrievedArticle(
            ticket_id=ticket.id,
            article_id=(
                candidate.article_id
            ),
            retrieval_method="tfidf",
            similarity_score=(
                candidate.similarity_score
            ),
            rank_position=(
                candidate.rank_position
            ),
            query_text=query_text,
        )

        db.add(retrieval)

    db.commit()

    response_results = [
        RetrievalResultResponse(
            article_id=(
                candidate.article_id
            ),
            title=candidate.title,
            category=candidate.category,
            summary=candidate.summary,
            similarity_score=(
                candidate.similarity_score
            ),
            rank_position=(
                candidate.rank_position
            ),
        )
        for candidate in candidates
    ]

    return TicketRetrievalResponse(
        ticket_id=ticket.id,
        query=query_text,
        retrieval_method="tfidf",
        result_count=len(
            response_results
        ),
        results=response_results,
    )


@router.get(
    "/{ticket_id}/retrievals",
    response_model=TicketRetrievalResponse,
)
def get_ticket_retrievals(
    ticket_id: int,
    db: Session = Depends(get_db),
) -> TicketRetrievalResponse:
    ticket = db.get(
        Ticket,
        ticket_id,
    )

    if ticket is None:
        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
            ),
            detail="Ticket not found",
        )

    statement = (
        select(
            RetrievedArticle,
            KnowledgeArticle,
        )
        .join(
            KnowledgeArticle,
            RetrievedArticle.article_id
            == KnowledgeArticle.id,
        )
        .where(
            RetrievedArticle.ticket_id
            == ticket_id,
            RetrievedArticle.retrieval_method
            == "tfidf",
        )
        .order_by(
            RetrievedArticle
            .rank_position
            .asc()
        )
    )

    rows = db.execute(
        statement
    ).all()

    response_results = [
        RetrievalResultResponse(
            article_id=article.id,
            title=article.title,
            category=article.category,
            summary=article.summary,
            similarity_score=round(
                retrieval.similarity_score,
                4,
            ),
            rank_position=(
                retrieval.rank_position
            ),
        )
        for retrieval, article in rows
    ]

    if rows:
        query_text = rows[0][0].query_text
    else:
        query_text = build_query_text(
            ticket
        )

    return TicketRetrievalResponse(
        ticket_id=ticket.id,
        query=query_text,
        retrieval_method="tfidf",
        result_count=len(
            response_results
        ),
        results=response_results,
    )