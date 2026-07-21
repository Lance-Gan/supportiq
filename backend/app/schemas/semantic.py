from pydantic import BaseModel


class SemanticIndexResponse(BaseModel):
    knowledge_count: int
    ticket_count: int
    embedding_model: str


class SemanticStatusResponse(BaseModel):
    connected: bool
    model_name: str
    model_loaded: bool
    knowledge_collection: str
    knowledge_count: int
    ticket_collection: str
    ticket_count: int


class SimilarTicketResponse(BaseModel):
    ticket_id: int
    title: str
    status: str
    category: str
    priority: str
    similarity_score: float
    rank_position: int


class SimilarTicketListResponse(BaseModel):
    ticket_id: int

    items: list[SimilarTicketResponse]
