"""Embedding service.

Default model: intfloat/multilingual-e5-small (English / Hindi / Bengali, 384-dim).
Per the model card, e5 expects 'query: ' and 'passage: ' prefixes.
"""
from typing import List, Optional
from langchain_community.embeddings import HuggingFaceEmbeddings
from app.config import get_settings
import logging

logger = logging.getLogger(__name__)


class EmbeddingService:
    def __init__(self):
        self.settings = get_settings()
        self._embeddings_model: Optional[HuggingFaceEmbeddings] = None
        self._is_e5 = "e5" in self.settings.embedding_model.lower()

    @property
    def embeddings(self) -> HuggingFaceEmbeddings:
        if self._embeddings_model is None:
            logger.info(f"Loading embedding model: {self.settings.embedding_model}")
            self._embeddings_model = HuggingFaceEmbeddings(
                model_name=self.settings.embedding_model,
                model_kwargs={'device': 'cpu'},
                encode_kwargs={'normalize_embeddings': True}
            )
            logger.info("Embedding model loaded")
        return self._embeddings_model

    def _prep_query(self, text: str) -> str:
        return f"query: {text}" if self._is_e5 else text

    def _prep_passage(self, text: str) -> str:
        return f"passage: {text}" if self._is_e5 else text

    def embed_text(self, text: str) -> List[float]:
        return self.embeddings.embed_query(self._prep_query(text))

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        return self.embeddings.embed_documents([self._prep_passage(t) for t in texts])


_embedding_service: Optional[EmbeddingService] = None


def get_embedding_service() -> EmbeddingService:
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService()
    return _embedding_service
