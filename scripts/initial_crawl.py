#!/usr/bin/env python3
"""Initial crawl script - run once to populate ChromaDB."""
import asyncio
import sys
import os
import json
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.crawler_service import get_crawler
from app.core.database import get_chroma_manager
from app.utils.text_processor import get_text_processor
from app.config import get_settings
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


async def main():
    logger.info("Starting initial AOT website crawl...")
    crawler = get_crawler()
    chroma = get_chroma_manager()
    text_processor = get_text_processor()
    settings = get_settings()

    results = await crawler.crawl_website()
    logger.info(f"Crawl completed: {results['pages_crawled']} pages, {results['documents_found']} documents")

    logger.info("Indexing content into ChromaDB...")
    indexed_count = 0

    for filepath in Path(settings.crawled_pages_dir).glob('*.json'):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                page_data = json.load(f)
            chunks = text_processor.chunk_text(page_data["content"])
            for chunk in chunks:
                chunk_id = f"{page_data['url']}_{chunk.chunk_id}"
                chroma.add_document(
                    collection_type="pages",
                    documents=[chunk.content],
                    metadatas=[{"url": page_data["url"], "title": page_data["title"],
                                "source_type": "page", "chunk_id": chunk.chunk_id}],
                    ids=[chunk_id]
                )
                indexed_count += 1
        except Exception as e:
            logger.error(f"Error indexing {filepath}: {e}")

    doc_count = 0
    for filepath in Path(settings.documents_dir).iterdir():
        ext = filepath.suffix.lower()
        try:
            if ext == '.pdf':
                from app.utils.pdf_extractor import get_pdf_extractor
                result = get_pdf_extractor().extract_text(str(filepath))
                chunks = text_processor.chunk_text(result["text"])
                for chunk in chunks:
                    chroma.add_document(
                        collection_type="docs",
                        documents=[chunk.content],
                        metadatas=[{"url": str(filepath),
                                    "title": result["metadata"].get("title") or filepath.name,
                                    "source_type": "pdf"}],
                        ids=[f"{filepath.name}_{chunk.chunk_id}"]
                    )
                    doc_count += 1
            elif ext in ['.docx', '.doc']:
                from app.utils.docx_extractor import get_docx_extractor
                result = get_docx_extractor().extract_text(str(filepath))
                chunks = text_processor.chunk_text(result["text"])
                for chunk in chunks:
                    chroma.add_document(
                        collection_type="docs",
                        documents=[chunk.content],
                        metadatas=[{"url": str(filepath),
                                    "title": result["metadata"].get("title") or filepath.name,
                                    "source_type": "docx"}],
                        ids=[f"{filepath.name}_{chunk.chunk_id}"]
                    )
                    doc_count += 1
        except Exception as e:
            logger.error(f"Error indexing doc {filepath.name}: {e}")

    counts = chroma.count_documents()
    logger.info("=" * 40)
    logger.info("Indexing Complete!")
    logger.info(f"Page chunks: {indexed_count}")
    logger.info(f"Doc chunks: {doc_count}")
    logger.info(f"Total in DB: pages={counts['pages']}, docs={counts['documents']}")
    logger.info("=" * 40)


if __name__ == "__main__":
    asyncio.run(main())
