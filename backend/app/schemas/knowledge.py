from datetime import datetime

from pydantic import BaseModel, ConfigDict


class KnowledgeArticleSummaryResponse(BaseModel):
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


class KnowledgeArticleDetailResponse(KnowledgeArticleSummaryResponse):
    content: str


class KnowledgeArticleListResponse(BaseModel):
    items: list[KnowledgeArticleSummaryResponse]

    total: int
    page: int
    page_size: int
    pages: int


class RetrievalResultResponse(BaseModel):
    article_id: int
    title: str
    category: str
    summary: str

    similarity_score: float
    rank_position: int

    keyword_score: float | None = None
    semantic_score: float | None = None
    hybrid_score: float | None = None


class TicketRetrievalResponse(BaseModel):
    ticket_id: int
    query: str
    retrieval_method: str
    result_count: int

    results: list[RetrievalResultResponse]
