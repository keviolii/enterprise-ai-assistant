"""OpenAI embedding service."""

import structlog
from openai import OpenAI

from app.config import get_settings

logger = structlog.get_logger()


class EmbeddingService:
    """Generates text embeddings via the OpenAI API."""

    def __init__(self) -> None:
        settings = get_settings()
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.embedding_model

    def embed_text(self, text: str) -> list[float]:
        """Return the embedding vector for a single text string."""
        response = self.client.embeddings.create(input=[text], model=self.model)
        return response.data[0].embedding

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Return embeddings for a batch of texts (max ~8 K tokens each)."""
        if not texts:
            return []
        response = self.client.embeddings.create(input=texts, model=self.model)
        return [item.embedding for item in sorted(response.data, key=lambda d: d.index)]


# Singleton
_service: EmbeddingService | None = None


def get_embedding_service() -> EmbeddingService:
    global _service
    if _service is None:
        _service = EmbeddingService()
    return _service
