import time
from functools import lru_cache

import chromadb

from app.core.config import settings


@lru_cache
def get_chroma_client():
    return chromadb.HttpClient(
        host=settings.chroma_host,
        port=settings.chroma_port,
        ssl=settings.chroma_ssl,
    )


def wait_for_chroma(
    attempts: int = 30,
    delay_seconds: float = 2.0,
) -> None:
    last_error: Exception | None = None

    for _ in range(attempts):
        try:
            get_chroma_client().heartbeat()
            return
        except Exception as error:
            last_error = error
            time.sleep(delay_seconds)

    raise RuntimeError("Chroma did not become ready.") from last_error


def get_knowledge_collection():
    return get_chroma_client().get_or_create_collection(
        name=(settings.chroma_knowledge_collection),
        embedding_function=None,
        configuration={
            "hnsw": {
                "space": "cosine",
            }
        },
        metadata={
            "entity_type": ("knowledge_article"),
            "embedding_model": (settings.embedding_model_name),
        },
    )


def get_ticket_collection():
    return get_chroma_client().get_or_create_collection(
        name=(settings.chroma_ticket_collection),
        embedding_function=None,
        configuration={
            "hnsw": {
                "space": "cosine",
            }
        },
        metadata={
            "entity_type": "ticket",
            "embedding_model": (settings.embedding_model_name),
        },
    )
