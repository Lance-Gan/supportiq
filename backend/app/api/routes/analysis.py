from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
)
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.knowledge_article import (
    KnowledgeArticle,
)
from app.models.retrieved_article import (
    RetrievedArticle,
)
from app.models.ticket import Ticket
from app.models.ticket_analysis import (
    TicketAnalysis,
)
from app.schemas.analysis import (
    FullAnalysisResponse,
)
from app.schemas.knowledge import (
    RetrievalResultResponse,
)
from app.services.analysis_pipeline import (
    FullAnalysisResult,
    KnowledgeBaseEmptyError,
    run_full_analysis,
)


router = APIRouter(
    prefix="/tickets",
    tags=["Full Analysis"],
)


def build_response_from_result(
    result: FullAnalysisResult,
) -> FullAnalysisResponse:
    article_results = [
        RetrievalResultResponse(
            article_id=(
                candidate.article_id
            ),
            title=candidate.title,
            category=candidate.category,
            summary=candidate.summary,
            similarity_score=(
                candidate
                .similarity_score
            ),
            rank_position=(
                candidate.rank_position
            ),
        )
        for candidate
        in result.related_articles
    ]

    record = result.analysis_record
    ticket = result.ticket

    return FullAnalysisResponse(
        ticket_id=ticket.id,
        title=ticket.title,
        category=(
            record.predicted_category
        ),
        category_confidence=(
            record.confidence_score
        ),
        priority=(
            record.predicted_priority
        ),
        priority_score=(
            record.priority_score
        ),
        missing_information=(
            record.missing_information
        ),
        completeness_score=(
            record.completeness_score
        ),
        retrieval_method=(
            record.retrieval_method
        ),
        retrieved_article_count=(
            record
            .retrieved_article_count
        ),
        related_articles=article_results,
        suggested_reply=(
            record.suggested_reply
        ),
        analysis_version=(
            record.analysis_version
        ),
        analyzed_at=record.analyzed_at,
    )


@router.post(
    "/{ticket_id}/full-analysis",
    response_model=FullAnalysisResponse,
)
def create_full_analysis(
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
) -> FullAnalysisResponse:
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

    try:
        result = run_full_analysis(
            db=db,
            ticket=ticket,
            top_k=top_k,
            min_score=min_score,
        )

    except KnowledgeBaseEmptyError as error:
        raise HTTPException(
            status_code=(
                status.HTTP_409_CONFLICT
            ),
            detail=str(error),
        ) from error

    return build_response_from_result(
        result
    )


@router.get(
    "/{ticket_id}/analysis",
    response_model=FullAnalysisResponse,
)
def get_saved_analysis(
    ticket_id: int,
    db: Session = Depends(get_db),
) -> FullAnalysisResponse:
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

    analysis_statement = select(
        TicketAnalysis
    ).where(
        TicketAnalysis.ticket_id
        == ticket_id
    )

    analysis_record = db.scalar(
        analysis_statement
    )

    if analysis_record is None:
        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
            ),
            detail=(
                "Full analysis has not "
                "been generated for this "
                "ticket"
            ),
        )

    retrieval_statement = (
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
            RetrievedArticle
            .retrieval_method
            == analysis_record
            .retrieval_method,
        )
        .order_by(
            RetrievedArticle
            .rank_position
            .asc()
        )
    )

    retrieval_rows = db.execute(
        retrieval_statement
    ).all()

    article_results = [
        RetrievalResultResponse(
            article_id=article.id,
            title=article.title,
            category=article.category,
            summary=article.summary,
            similarity_score=round(
                retrieval
                .similarity_score,
                4,
            ),
            rank_position=(
                retrieval.rank_position
            ),
        )
        for retrieval, article
        in retrieval_rows
    ]

    return FullAnalysisResponse(
        ticket_id=ticket.id,
        title=ticket.title,
        category=(
            analysis_record
            .predicted_category
        ),
        category_confidence=(
            analysis_record
            .confidence_score
        ),
        priority=(
            analysis_record
            .predicted_priority
        ),
        priority_score=(
            analysis_record
            .priority_score
        ),
        missing_information=(
            analysis_record
            .missing_information
        ),
        completeness_score=(
            analysis_record
            .completeness_score
        ),
        retrieval_method=(
            analysis_record
            .retrieval_method
        ),
        retrieved_article_count=(
            analysis_record
            .retrieved_article_count
        ),
        related_articles=(
            article_results
        ),
        suggested_reply=(
            analysis_record
            .suggested_reply
        ),
        analysis_version=(
            analysis_record
            .analysis_version
        ),
        analyzed_at=(
            analysis_record.analyzed_at
        ),
    )