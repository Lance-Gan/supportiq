from dataclasses import dataclass

from app.services.semantic.chroma_store import (
    get_knowledge_collection,
    get_ticket_collection,
)
from app.services.semantic.embedding import (
    get_embedding_service,
)


@dataclass(frozen=True)
class SemanticArticleCandidate:
    article_id: int
    title: str
    category: str
    similarity_score: float
    rank_position: int


@dataclass(frozen=True)
class SimilarTicketCandidate:
    ticket_id: int
    title: str
    status: str
    category: str
    priority: str
    similarity_score: float
    rank_position: int


def distance_to_similarity(
    distance: float,
) -> float:
    similarity = 1.0 - distance

    return round(
        max(
            0.0,
            min(1.0, similarity),
        ),
        4,
    )


def retrieve_articles_semantic(
    query: str,
    top_k: int = 10,
) -> list[SemanticArticleCandidate]:
    cleaned_query = query.strip()

    if not cleaned_query:
        return []

    collection = get_knowledge_collection()

    count = collection.count()

    if count == 0:
        return []

    query_embedding = get_embedding_service().encode_query(cleaned_query)

    response = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, count),
        include=[
            "metadatas",
            "distances",
        ],
    )

    metadatas = (response.get("metadatas") or [[]])[0]

    distances = (response.get("distances") or [[]])[0]

    results: list[SemanticArticleCandidate] = []

    for index, (
        metadata,
        distance,
    ) in enumerate(
        zip(
            metadatas,
            distances,
            strict=False,
        ),
        start=1,
    ):
        if metadata is None:
            continue

        results.append(
            SemanticArticleCandidate(
                article_id=int(metadata["article_id"]),
                title=str(metadata["title"]),
                category=str(metadata["category"]),
                similarity_score=(distance_to_similarity(float(distance))),
                rank_position=index,
            )
        )

    return results


def retrieve_similar_tickets(
    *,
    query: str,
    current_ticket_id: int,
    top_k: int = 5,
    resolved_only: bool = True,
) -> list[SimilarTicketCandidate]:
    collection = get_ticket_collection()

    count = collection.count()

    if count <= 1:
        return []

    query_embedding = get_embedding_service().encode_query(query)

    candidate_count = min(
        max(top_k * 4, top_k + 1),
        count,
    )

    response = collection.query(
        query_embeddings=[query_embedding],
        n_results=candidate_count,
        include=[
            "metadatas",
            "distances",
        ],
    )

    metadatas = (response.get("metadatas") or [[]])[0]

    distances = (response.get("distances") or [[]])[0]

    candidates: list[SimilarTicketCandidate] = []

    for metadata, distance in zip(
        metadatas,
        distances,
        strict=False,
    ):
        if metadata is None:
            continue

        ticket_id = int(metadata["ticket_id"])

        if ticket_id == current_ticket_id:
            continue

        status = str(metadata["status"])

        if resolved_only and status not in {
            "resolved",
            "closed",
        }:
            continue

        candidates.append(
            SimilarTicketCandidate(
                ticket_id=ticket_id,
                title=str(metadata["title"]),
                status=status,
                category=str(metadata["category"]),
                priority=str(metadata["priority"]),
                similarity_score=(distance_to_similarity(float(distance))),
                rank_position=(len(candidates) + 1),
            )
        )

        if len(candidates) >= top_k:
            break

    return candidates
