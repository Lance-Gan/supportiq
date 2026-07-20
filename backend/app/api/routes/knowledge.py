from typing import Annotated

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    status,
)
from sqlalchemy import (
    or_,
    select,
)
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.knowledge_article import (
    KnowledgeArticle,
)
from app.schemas.knowledge import (
    KnowledgeArticleDetailResponse,
    KnowledgeArticleSummaryResponse,
)


router = APIRouter(
    prefix="/knowledge",
    tags=["Knowledge Base"],
)


@router.get(
    "/articles",
    response_model=list[
        KnowledgeArticleSummaryResponse
    ],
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
) -> list[KnowledgeArticle]:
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

    statement = select(
        KnowledgeArticle
    )

    if conditions:
        statement = statement.where(
            *conditions
        )

    offset = (
        page - 1
    ) * page_size

    statement = (
        statement
        .order_by(
            KnowledgeArticle.title.asc()
        )
        .offset(offset)
        .limit(page_size)
    )

    articles = db.scalars(
        statement
    ).all()

    return list(articles)


@router.get(
    "/articles/{article_id}",
    response_model=(
        KnowledgeArticleDetailResponse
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
