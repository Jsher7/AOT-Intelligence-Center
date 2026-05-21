#!/usr/bin/env python3
"""Reset ChromaDB collections and re-index all crawled pages + uploaded docs.

Use this after swapping embedding models (the vector dimensions change).
Run from backend/ with the venv activated:
    python ../scripts/reindex.py
"""
import sys
import os
import json
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import get_chroma_manager
from app.utils.text_processor import get_text_processor
from app.config import get_settings
import logging

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def main():
    chroma = get_chroma_manager()
    text_processor = get_text_processor()
    settings = get_settings()

    logger.info(f"Embedding model: {settings.embedding_model}")
    logger.info("Resetting existing ChromaDB collections...")
    chroma.reset_collections()

    indexed_pages = 0
    crawled_dir = Path(settings.crawled_pages_dir)
    json_files = list(crawled_dir.glob("*.json"))
    logger.info(f"Indexing {len(json_files)} crawled pages...")

    for filepath in json_files:
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                page_data = json.load(f)
            content = page_data.get("content", "")
            if not content.strip():
                continue
            page_title = page_data.get("title", "Untitled")
            chunks = text_processor.chunk_text(content)
            for chunk in chunks:
                if len(chunk.content.strip()) < 50:
                    continue
                # Prepend the page title to each chunk so the embedder can
                # latch onto title text (essential for stats-heavy pages
                # where the body is mostly numbers, e.g. Placement Highlights).
                doc_text = f"{page_title}\n\n{chunk.content}"
                chunk_id = f"{page_data['url']}_{chunk.chunk_id}"
                chroma.add_document(
                    collection_type="pages",
                    documents=[doc_text],
                    metadatas=[{
                        "url": page_data["url"],
                        "title": page_title,
                        "source_type": "page",
                        "chunk_id": chunk.chunk_id,
                    }],
                    ids=[chunk_id],
                )
                indexed_pages += 1
        except Exception as e:
            logger.error(f"Error indexing {filepath.name}: {e}")

    indexed_docs = 0
    docs_dir = Path(settings.documents_dir)
    if docs_dir.exists():
        for filepath in docs_dir.iterdir():
            ext = filepath.suffix.lower()
            try:
                if ext == ".pdf":
                    from app.utils.pdf_extractor import get_pdf_extractor
                    result = get_pdf_extractor().extract_text(str(filepath))
                elif ext in {".docx", ".doc"}:
                    from app.utils.docx_extractor import get_docx_extractor
                    result = get_docx_extractor().extract_text(str(filepath))
                else:
                    continue
                if not (result.get("text") or "").strip():
                    # Image-only PDFs (e.g. designer brochures with no text
                    # layer) yield zero chars from PyMuPDF. Skip them — an
                    # empty chunk would otherwise match queries on metadata
                    # alone and lure the LLM into hallucinating around the
                    # filename.
                    logger.warning(f"Skipping {filepath.name}: no extractable text (image-only?)")
                    continue
                doc_title = result["metadata"].get("title") or filepath.name
                chunks = text_processor.chunk_text(result["text"])
                for chunk in chunks:
                    if len(chunk.content.strip()) < 50:
                        continue
                    doc_text = f"{doc_title}\n\n{chunk.content}"
                    chroma.add_document(
                        collection_type="docs",
                        documents=[doc_text],
                        metadatas=[{
                            "url": str(filepath),
                            "title": doc_title,
                            "source_type": ext.lstrip("."),
                        }],
                        ids=[f"{filepath.name}_{chunk.chunk_id}"],
                    )
                    indexed_docs += 1
            except Exception as e:
                logger.error(f"Error indexing doc {filepath.name}: {e}")

    counts = chroma.count_documents()
    logger.info("=" * 40)
    logger.info(f"Pages indexed:     {indexed_pages}")
    logger.info(f"Doc chunks indexed:{indexed_docs}")
    logger.info(f"Totals in DB:      pages={counts['pages']} docs={counts['documents']}")
    logger.info("=" * 40)


if __name__ == "__main__":
    main()
