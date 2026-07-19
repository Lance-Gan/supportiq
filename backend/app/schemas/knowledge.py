from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
)


class KnowledgeArticleListItem(
    BaseModel
):
    model_config = ConfigDict(
        from_attributes=True,
    )

    id: int
    slug: str
    title: str
    summary: str
    category: str
    source_file: str
    is_active: bool
    created_at: datetime
    updated_at: datetime


class KnowledgeArticleResponse(
    KnowledgeArticleListItem
):
    content: str


class KnowledgeArticleListResponse(
    BaseModel
):
    items: list[
        KnowledgeArticleListItem
    ]

    total: int
    page: int
    page_size: int
    pages: int


class RetrievalResultResponse(
    BaseModel
):
    article_id: int
    title: str
    category: str
    summary: str

    similarity_score: float
    rank_position: int


class TicketRetrievalResponse(
    BaseModel
):
    ticket_id: int
    query: str
    retrieval_method: str
    result_count: int

    results: list[
        RetrievalResultResponse
    ]