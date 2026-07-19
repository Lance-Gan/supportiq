from datetime import datetime

from pydantic import BaseModel

from app.schemas.knowledge import (
    RetrievalResultResponse,
)


class FullAnalysisResponse(
    BaseModel
):
    ticket_id: int
    title: str

    category: str
    category_confidence: float

    priority: str
    priority_score: int

    missing_information: list[str]
    completeness_score: float

    retrieval_method: str
    retrieved_article_count: int

    related_articles: list[
        RetrievalResultResponse
    ]

    suggested_reply: str

    analysis_version: str
    analyzed_at: datetime