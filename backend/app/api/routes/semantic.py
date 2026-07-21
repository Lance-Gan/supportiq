from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
)
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import get_db
from app.models.ticket import Ticket
from app.schemas.semantic import (
    SemanticIndexResponse,
    SemanticStatusResponse,
    SimilarTicketListResponse,
    SimilarTicketResponse,
)
from app.services.semantic.chroma_store import (
    get_chroma_client,
    get_knowledge_collection,
    get_ticket_collection,
)
from app.services.semantic.documents import (
    build_ticket_document,
)
from app.services.semantic.embedding import (
    get_embedding_service,
)
from app.services.semantic.indexer import (
    index_all,
)
from app.services.semantic.retriever import (
    retrieve_similar_tickets,
)

router = APIRouter(
    tags=["Semantic Search"],
)


@router.get(
    "/semantic/status",
    response_model=(SemanticStatusResponse),
)
def get_semantic_status() -> SemanticStatusResponse:
    get_chroma_client().heartbeat()

    embedding_service = get_embedding_service()

    knowledge_collection = get_knowledge_collection()

    ticket_collection = get_ticket_collection()

    return SemanticStatusResponse(
        connected=True,
        model_name=(settings.embedding_model_name),
        model_loaded=(embedding_service.is_loaded),
        knowledge_collection=(settings.chroma_knowledge_collection),
        knowledge_count=(knowledge_collection.count()),
        ticket_collection=(settings.chroma_ticket_collection),
        ticket_count=(ticket_collection.count()),
    )


@router.post(
    "/semantic/index",
    response_model=(SemanticIndexResponse),
)
def rebuild_semantic_index(
    db: Session = Depends(get_db),
) -> SemanticIndexResponse:
    result = index_all(db)

    return SemanticIndexResponse(
        knowledge_count=(result.knowledge_count),
        ticket_count=(result.ticket_count),
        embedding_model=(settings.embedding_model_name),
    )


@router.get(
    "/tickets/{ticket_id}/similar",
    response_model=(SimilarTicketListResponse),
)
def get_similar_tickets(
    ticket_id: int,
    db: Session = Depends(get_db),
    top_k: Annotated[
        int,
        Query(ge=1, le=10),
    ] = 5,
    resolved_only: bool = True,
) -> SimilarTicketListResponse:
    ticket = db.get(
        Ticket,
        ticket_id,
    )

    if ticket is None:
        raise HTTPException(
            status_code=(status.HTTP_404_NOT_FOUND),
            detail="Ticket not found",
        )

    query = build_ticket_document(ticket)

    candidates = retrieve_similar_tickets(
        query=query,
        current_ticket_id=(ticket.id),
        top_k=top_k,
        resolved_only=(resolved_only),
    )

    return SimilarTicketListResponse(
        ticket_id=ticket.id,
        items=[
            SimilarTicketResponse(
                ticket_id=(candidate.ticket_id),
                title=(candidate.title),
                status=(candidate.status),
                category=(candidate.category),
                priority=(candidate.priority),
                similarity_score=(candidate.similarity_score),
                rank_position=(candidate.rank_position),
            )
            for candidate in candidates
        ],
    )
