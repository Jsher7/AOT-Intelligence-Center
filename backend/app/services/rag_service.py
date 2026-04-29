"""RAG (Retrieval-Augmented Generation) service."""
from typing import List, Dict, Any, Optional, Tuple
from app.core.database import get_chroma_manager
from app.services.llm_service import get_llm_service
from app.services.domain_guard import get_domain_guard
from app.models.schemas import SourceReference, SourceType
from app.config import get_settings
import logging

logger = logging.getLogger(__name__)


class RAGService:
    def __init__(self):
        self.settings = get_settings()
        self.chroma = get_chroma_manager()
        self.llm = get_llm_service()
        self.guard = get_domain_guard()

    def _format_sources(self, results: Dict[str, Any]) -> List[SourceReference]:
        sources = []
        if not results or not results.get('ids'):
            return sources
        ids = results['ids'][0]
        documents = results.get('documents', [[]])[0]
        metadatas = results.get('metadatas', [[]])[0]
        distances = results.get('distances', [[]])[0]
        for i, doc_id in enumerate(ids):
            sources.append(SourceReference(
                title=metadatas[i].get('title', 'Untitled'),
                url=metadatas[i].get('url', metadatas[i].get('source', 'N/A')),
                source_type=SourceType(metadatas[i].get('source_type', 'page')),
                relevance_score=1.0 - distances[i] if distances else 0.5,
                excerpt=documents[i][:200] + "..." if len(documents[i]) > 200 else documents[i]
            ))
        return sources

    def retrieve(self, query: str, n_results: int = 5) -> Tuple[str, List[SourceReference]]:
        try:
            pages_results = self.chroma.search(query, "pages", n_results)
            docs_results = self.chroma.search(query, "documents", n_results)
            page_sources = self._format_sources(pages_results)
            doc_sources = self._format_sources(docs_results)
            all_sources = sorted(page_sources + doc_sources,
                                 key=lambda x: x.relevance_score, reverse=True)[:n_results]
            context_parts = [
                f"[Source {i+1}: {s.title}](From: {s.url})\n{s.excerpt}\n"
                for i, s in enumerate(all_sources)
            ]
            return "\n\n".join(context_parts), all_sources
        except Exception as e:
            logger.error(f"Retrieval error: {e}")
            return "", []

    def is_aot_related_with_semantic(self, query: str,
                                      threshold: float = 0.7) -> Tuple[bool, float]:
        result = self.guard.check_domain_relevance(query)
        if result.is_aot_related:
            return True, result.confidence
        try:
            results = self.chroma.search(query, "pages", n_results=1)
            if results and results.get('distances'):
                similarity = 1.0 - results['distances'][0][0]
                if similarity > threshold:
                    return True, similarity
        except Exception:
            pass
        return False, 0.0

    def chat(self, query: str, n_results: int = 5) -> Tuple[str, List[SourceReference]]:
        is_related, _ = self.is_aot_related_with_semantic(query)
        if not is_related:
            return self.guard.get_rejection_response(), []
        if self.guard.is_greeting(query):
            return self.guard.get_greeting_response(), []
        context, sources = self.retrieve(query, n_results)
        if not context:
            return ("I apologize, but I couldn't find relevant information in our database. "
                    "Please try rephrasing your question or visit https://aot.edu.in/"), []
        response = self.llm.generate(query, context)
        return response, sources


_rag_service: Optional[RAGService] = None


def get_rag_service() -> RAGService:
    global _rag_service
    if _rag_service is None:
        _rag_service = RAGService()
    return _rag_service
