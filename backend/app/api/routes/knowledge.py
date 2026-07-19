from math import ceil
from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
)
from sqlalchemy import (
    func,
    or_,
    select,
)
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.knowledge_article import (
    KnowledgeArticle,
)
from app.schemas.knowledge import (
    KnowledgeArticleListResponse,
    KnowledgeArticleResponse,
)


router = APIRouter(
    prefix="/knowledge/articles",
    tags=["Knowledge Base"],
)


@router.get(
    "",
    response_model=(
        KnowledgeArticleListResponse
    ),
)
def list_knowledge_articles(
    db: Session = Depends(get_db),
    page: Annotated[
        int,
        Query(ge=1),
    ] = 1,
    page_size: Annotated[
        int,
        Query(ge=1, le=100),
    ] = 20,
    category: Annotated[
        str | None,
        Query(
            min_length=1,
            max_length=50,
        ),
    ] = None,
    search: Annotated[
        str | None,
        Query(
            min_length=1,
            max_length=100,
        ),
    ] = None,
    active_only: Annotated[
        bool,
        Query(),
    ] = True,
) -> KnowledgeArticleListResponse:
    conditions = []

    if active_only:
        conditions.append(
            KnowledgeArticle.is_active.is_(
                True
            )
        )

    if category is not None:
        conditions.append(
            KnowledgeArticle.category
            == category
        )

    if search is not None:
        normalized_search = search.strip()

        if normalized_search:
            pattern = (
                f"%{normalized_search}%"
            )

            conditions.append(
                or_(
                    KnowledgeArticle.title.ilike(
                        pattern
                    ),
                    KnowledgeArticle.summary.ilike(
                        pattern
                    ),
                    KnowledgeArticle.content.ilike(
                        pattern
                    ),
                )
            )

    count_statement = select(
        func.count(
            KnowledgeArticle.id
        )
    )

    article_statement = select(
        KnowledgeArticle
    )

    if conditions:
        count_statement = (
            count_statement.where(
                *conditions
            )
        )

        article_statement = (
            article_statement.where(
                *conditions
            )
        )

    offset = (page - 1) * page_size

    article_statement = (
        article_statement
        .order_by(
            KnowledgeArticle.title.asc()
        )
        .offset(offset)
        .limit(page_size)
    )

    total = db.scalar(
        count_statement
    ) or 0

    articles = list(
        db.scalars(
            article_statement
        ).all()
    )

    pages = (
        ceil(total / page_size)
        if total > 0
        else 0
    )

    return KnowledgeArticleListResponse(
        items=articles,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


@router.get(
    "/{article_id}",
    response_model=(
        KnowledgeArticleResponse
    ),
)
def get_knowledge_article(
    article_id: int,
    db: Session = Depends(get_db),
) -> KnowledgeArticle:
    article = db.get(
        KnowledgeArticle,
        article_id,
    )

    if article is None:
        raise HTTPException(
            status_code=(
                status.HTTP_404_NOT_FOUND
            ),
            detail=(
                "Knowledge article "
                "not found"
            ),
        )

    return article