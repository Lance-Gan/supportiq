from datetime import UTC, datetime
from math import ceil
from typing import Annotated, Literal

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
)
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.ticket import Ticket
from app.schemas.ticket import (
    TicketCreate,
    TicketListResponse,
    TicketPriority,
    TicketResponse,
    TicketStatus,
    TicketStatusUpdate,
)
from app.services.analyzer import (
    TicketAnalysisResult,
    analyze_ticket_text,
)


router = APIRouter(
    prefix="/tickets",
    tags=["Tickets"],
)


def apply_analysis(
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
        UTC,
    ).replace(
        tzinfo=None,
    )


@router.post(
    "",
    response_model=TicketResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_ticket(
    ticket_data: TicketCreate,
    db: Session = Depends(get_db),
) -> Ticket:
    analysis = analyze_ticket_text(
        title=ticket_data.title,
        description=ticket_data.description,
    )

    ticket = Ticket(
        title=ticket_data.title,
        description=ticket_data.description,
    )

    apply_analysis(
        ticket=ticket,
        analysis=analysis,
    )

    db.add(ticket)
    db.commit()
    db.refresh(ticket)

    return ticket


@router.get(
    "",
    response_model=TicketListResponse,
)
def list_tickets(
    db: Session = Depends(get_db),
    page: Annotated[
        int,
        Query(ge=1),
    ] = 1,
    page_size: Annotated[
        int,
        Query(ge=1, le=100),
    ] = 20,
    ticket_status: Annotated[
        TicketStatus | None,
        Query(alias="status"),
    ] = None,
    category: Annotated[
        str | None,
        Query(min_length=1, max_length=50),
    ] = None,
    priority: Annotated[
        TicketPriority | None,
        Query(),
    ] = None,
    search: Annotated[
        str | None,
        Query(min_length=1, max_length=100),
    ] = None,
    sort_by: Annotated[
        Literal[
            "id",
            "created_at",
            "updated_at",
        ],
        Query(),
    ] = "created_at",
    sort_order: Annotated[
        Literal["asc", "desc"],
        Query(),
    ] = "desc",
) -> TicketListResponse:
    conditions = []

    if ticket_status is not None:
        conditions.append(
            Ticket.status == ticket_status
        )

    if category is not None:
        conditions.append(
            Ticket.category == category
        )

    if priority is not None:
        conditions.append(
            Ticket.priority == priority
        )

    if search is not None:
        normalized_search = search.strip()

        if normalized_search:
            search_pattern = (
                f"%{normalized_search}%"
            )

            conditions.append(
                or_(
                    Ticket.title.ilike(
                        search_pattern
                    ),
                    Ticket.description.ilike(
                        search_pattern
                    ),
                )
            )

    count_statement = select(
        func.count(Ticket.id)
    )

    ticket_statement = select(Ticket)

    if conditions:
        count_statement = (
            count_statement.where(*conditions)
        )

        ticket_statement = (
            ticket_statement.where(*conditions)
        )

    sort_columns = {
        "id": Ticket.id,
        "created_at": Ticket.created_at,
        "updated_at": Ticket.updated_at,
    }

    sort_column = sort_columns[sort_by]

    if sort_order == "asc":
        sort_expression = sort_column.asc()
    else:
        sort_expression = sort_column.desc()

    offset = (page - 1) * page_size

    ticket_statement = (
        ticket_statement
        .order_by(
            sort_expression,
            Ticket.id.desc(),
        )
        .offset(offset)
        .limit(page_size)
    )

    total = db.scalar(
        count_statement
    ) or 0

    tickets = list(
        db.scalars(
            ticket_statement
        ).all()
    )

    pages = (
        ceil(total / page_size)
        if total > 0
        else 0
    )

    return TicketListResponse(
        items=tickets,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


@router.get(
    "/{ticket_id}",
    response_model=TicketResponse,
)
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
) -> Ticket:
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

    return ticket


@router.post(
    "/{ticket_id}/analyze",
    response_model=TicketResponse,
)
def analyze_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
) -> Ticket:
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

    analysis = analyze_ticket_text(
        title=ticket.title,
        description=ticket.description,
    )

    apply_analysis(
        ticket=ticket,
        analysis=analysis,
    )

    db.commit()
    db.refresh(ticket)

    return ticket


@router.patch(
    "/{ticket_id}/status",
    response_model=TicketResponse,
)
def update_ticket_status(
    ticket_id: int,
    status_data: TicketStatusUpdate,
    db: Session = Depends(get_db),
) -> Ticket:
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

    ticket.status = status_data.status

    db.commit()
    db.refresh(ticket)

    return ticket


@router.delete(
    "/{ticket_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
) -> None:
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

    db.delete(ticket)
    db.commit()