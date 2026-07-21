from functools import lru_cache

from sentence_transformers import (
    SentenceTransformer,
)

from app.core.config import settings

QUERY_INSTRUCTION = "Represent this sentence for searching relevant passages: "


class EmbeddingService:
    def __init__(self) -> None:
        self._model: SentenceTransformer | None = None

    @property
    def is_loaded(self) -> bool:
        return self._model is not None

    def get_model(
        self,
    ) -> SentenceTransformer:
        if self._model is None:
            self._model = SentenceTransformer(
                settings.embedding_model_source,
                device=(settings.embedding_device),
            )

        return self._model

    def encode_documents(
        self,
        documents: list[str],
    ) -> list[list[float]]:
        if not documents:
            return []

        model = self.get_model()

        embeddings = model.encode(
            documents,
            batch_size=(settings.embedding_batch_size),
            show_progress_bar=False,
            normalize_embeddings=True,
            convert_to_numpy=True,
        )

        return embeddings.tolist()

    def encode_query(
        self,
        query: str,
    ) -> list[float]:
        cleaned_query = query.strip()

        if not cleaned_query:
            raise ValueError("Query cannot be blank.")

        model = self.get_model()

        embedding = model.encode(
            (QUERY_INSTRUCTION + cleaned_query),
            show_progress_bar=False,
            normalize_embeddings=True,
            convert_to_numpy=True,
        )

        return embedding.tolist()


@lru_cache
def get_embedding_service() -> EmbeddingService:
    return EmbeddingService()
