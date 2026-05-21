"""RAG (Retrieval-Augmented Generation) service."""
from typing import List, Dict, Any, Optional, Tuple
from app.core.database import get_chroma_manager
from app.services.llm_service import get_llm_service
from app.services.domain_guard import get_domain_guard
from app.models.schemas import SourceReference, SourceType
from app.core.prompts import NO_CONTEXT_BY_LANG
from app.utils.language import detect_language
from app.config import get_settings
import logging

logger = logging.getLogger(__name__)


class RAGService:
    def __init__(self):
        self.settings = get_settings()
        self.chroma = get_chroma_manager()
        self.llm = get_llm_service()
        self.guard = get_domain_guard()

    # The UI shows the short excerpt; the LLM needs the full chunk.
    _UI_EXCERPT_CHARS = 200
    _LLM_CONTEXT_CHARS = 1200  # per chunk; ~5 chunks * 1200 = ~6 KB << qwen 4k tokens

    def _hits_to_records(self, results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Flatten one chroma query result into a list of dicts containing both
        the full document text (for the LLM context) and the short excerpt
        (for UI display)."""
        records: List[Dict[str, Any]] = []
        if not results or not results.get('ids'):
            return records
        ids = results['ids'][0]
        documents = results.get('documents', [[]])[0]
        metadatas = results.get('metadatas', [[]])[0]
        distances = results.get('distances', [[]])[0]
        for i, _ in enumerate(ids):
            doc = documents[i]
            meta = metadatas[i]
            records.append({
                "full_text": doc,
                "title": meta.get('title', 'Untitled'),
                "url": meta.get('url', meta.get('source', 'N/A')),
                "source_type": meta.get('source_type', 'page'),
                "relevance": 1.0 - distances[i] if distances else 0.5,
            })
        return records

    def retrieve(self, query: str, n_results: int = 5) -> Tuple[str, List[SourceReference]]:
        try:
            # Over-fetch from each collection so we have headroom to dedup by
            # URL — large pages (e.g. year-wise-placement-records.json @ 171KB)
            # otherwise produce many near-duplicate chunks that crowd out
            # other relevant pages from the top n_results.
            overfetch = max(n_results * 3, 12)
            pages_records = self._hits_to_records(self.chroma.search(query, "pages", overfetch))
            docs_records = self._hits_to_records(self.chroma.search(query, "documents", overfetch))

            merged = sorted(pages_records + docs_records,
                            key=lambda r: r["relevance"], reverse=True)
            # Keep the highest-scoring chunk per unique URL.
            deduped: List[Dict[str, Any]] = []
            seen_urls: set = set()
            for rec in merged:
                if rec["url"] in seen_urls:
                    continue
                seen_urls.add(rec["url"])
                deduped.append(rec)
                if len(deduped) >= n_results:
                    break

            # Context for the LLM uses the FULL chunk text (truncated only at
            # _LLM_CONTEXT_CHARS to keep total context well within model limits).
            context_parts = [
                f"[Source {i+1}: {r['title']}](From: {r['url']})\n"
                f"{r['full_text'][:self._LLM_CONTEXT_CHARS]}\n"
                for i, r in enumerate(deduped)
            ]
            # Source references for UI use the short excerpt.
            sources = [
                SourceReference(
                    title=r["title"],
                    url=r["url"],
                    source_type=SourceType(r["source_type"]),
                    relevance_score=r["relevance"],
                    excerpt=(r["full_text"][:self._UI_EXCERPT_CHARS] + "...")
                            if len(r["full_text"]) > self._UI_EXCERPT_CHARS
                            else r["full_text"],
                )
                for r in deduped
            ]
            return "\n\n".join(context_parts), sources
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
        lang = detect_language(query)
        is_related, _ = self.is_aot_related_with_semantic(query)
        if not is_related:
            return self.guard.get_rejection_response(query), []
        if self.guard.is_greeting(query):
            return self.guard.get_greeting_response(query), []
        context, sources = self.retrieve(query, n_results)
        if not context:
            return NO_CONTEXT_BY_LANG.get(lang, NO_CONTEXT_BY_LANG["en"]), []
        response = self.llm.generate(query, context, language=lang)
        return response, sources


_rag_service: Optional[RAGService] = None


def get_rag_service() -> RAGService:
    global _rag_service
    if _rag_service is None:
        _rag_service = RAGService()
    return _rag_service
