"""
ChromaDB setup and management.
"""
import chromadb
from chromadb.config import Settings as ChromaSettings
from chromadb.utils import embedding_functions
from typing import List, Dict, Any, Optional
import os
from app.config import get_settings


class _E5PrefixedEmbeddingFunction:
    """Wraps a chromadb embedding function so e5 models receive their
    required 'query: ' and 'passage: ' prefixes.
    Chroma uses the same callable for both indexing and querying — we cannot
    know which side is calling, so for symmetry we treat all calls as passages
    here, and queries are prefixed at the search-call site instead."""

    def __init__(self, inner, is_e5: bool):
        self._inner = inner
        self._is_e5 = is_e5

    def __call__(self, input):
        if self._is_e5:
            input = [f"passage: {t}" for t in input]
        return self._inner(input)

    def name(self) -> str:
        try:
            return self._inner.name()
        except Exception:
            return "wrapped_st"


class ChromaManager:
    def __init__(self):
        self.settings = get_settings()
        self._client: Optional[chromadb.Client] = None
        self._embedding_fn = None
        self._raw_embedding_fn = None
        self._pages_collection = None
        self._docs_collection = None
        self._is_e5 = "e5" in self.settings.embedding_model.lower()

    def _ensure_raw_embedder(self):
        if self._raw_embedding_fn is None:
            self._raw_embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
                model_name=self.settings.embedding_model, device="cpu",
            )
        return self._raw_embedding_fn

    @property
    def client(self) -> chromadb.Client:
        if self._client is None:
            persist_dir = self.settings.chroma_persist_dir
            os.makedirs(persist_dir, exist_ok=True)
            self._client = chromadb.PersistentClient(
                path=persist_dir,
                settings=ChromaSettings(anonymized_telemetry=False, allow_reset=True)
            )
        return self._client

    @property
    def embedding_function(self):
        if self._embedding_fn is None:
            base = self._ensure_raw_embedder()
            self._embedding_fn = _E5PrefixedEmbeddingFunction(base, is_e5=self._is_e5)
        return self._embedding_fn

    def get_pages_collection(self) -> chromadb.Collection:
        if self._pages_collection is None:
            self._pages_collection = self.client.get_or_create_collection(
                name=self.settings.chroma_collection_pages,
                embedding_function=self.embedding_function,
                metadata={"description": "AOT website pages"}
            )
        return self._pages_collection

    def get_docs_collection(self) -> chromadb.Collection:
        if self._docs_collection is None:
            self._docs_collection = self.client.get_or_create_collection(
                name=self.settings.chroma_collection_docs,
                embedding_function=self.embedding_function,
                metadata={"description": "AOT documents (PDFs, DOCX)"}
            )
        return self._docs_collection

    def add_document(self, collection_type: str, documents: List[str],
                     metadatas: List[Dict[str, Any]], ids: List[str]) -> None:
        collection = (self.get_pages_collection() if collection_type == "pages"
                      else self.get_docs_collection())
        collection.add(documents=documents, metadatas=metadatas, ids=ids)

    def search(self, query: str, collection_type: str = "pages",
               n_results: int = 5, where: Optional[Dict] = None) -> Dict[str, Any]:
        collection = (self.get_pages_collection() if collection_type == "pages"
                      else self.get_docs_collection())
        # For e5 we bypass the passage-prefixing wrapper and embed the query
        # ourselves with the 'query: ' prefix, reusing the cached raw embedder.
        if self._is_e5:
            base = self._ensure_raw_embedder()
            query_emb = base([f"query: {query}"])
            return collection.query(
                query_embeddings=query_emb,
                n_results=n_results,
                where=where,
                include=["documents", "metadatas", "distances"],
            )
        return collection.query(
            query_texts=[query],
            n_results=n_results,
            where=where,
            include=["documents", "metadatas", "distances"],
        )

    def reset_collections(self) -> None:
        """Delete pages and docs collections so they can be re-created with a
        different embedding dimension. Used when swapping embedding models."""
        for name in (self.settings.chroma_collection_pages,
                     self.settings.chroma_collection_docs):
            try:
                self.client.delete_collection(name=name)
            except Exception:
                pass
        self._pages_collection = None
        self._docs_collection = None

    def count_documents(self) -> Dict[str, int]:
        return {
            "pages": self.get_pages_collection().count(),
            "documents": self.get_docs_collection().count()
        }

    def health_check(self) -> bool:
        try:
            self.client.heartbeat()
            return True
        except Exception:
            return False


_chroma_manager: Optional[ChromaManager] = None


def get_chroma_manager() -> ChromaManager:
    global _chroma_manager
    if _chroma_manager is None:
        _chroma_manager = ChromaManager()
    return _chroma_manager
