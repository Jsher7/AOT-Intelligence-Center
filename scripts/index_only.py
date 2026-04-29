#!/usr/bin/env python3
"""Index only - reads existing crawled pages and indexes them into ChromaDB."""
import sys
import os
import json
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import get_chroma_manager
from app.utils.text_processor import get_text_processor
from app.config import get_settings
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def main():
    logger.info("Starting indexing of existing crawled pages...")
    chroma = get_chroma_manager()
    text_processor = get_text_processor()
    settings = get_settings()

    indexed_count = 0
    
    crawled_dir = Path(settings.crawled_pages_dir)
    json_files = list(crawled_dir.glob('*.json'))
    logger.info(f"Found {len(json_files)} JSON files to index")
    
    for filepath in json_files:
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                page_data = json.load(f)
            
            content = page_data.get("content", "")
            if not content:
                logger.warning(f"Empty content for {filepath.name}, skipping")
                continue
                
            chunks = text_processor.chunk_text(content)
            
            for chunk in chunks:
                chunk_id = f"{page_data['url']}_{chunk.chunk_id}"
                chroma.add_document(
                    collection_type="pages",
                    documents=[chunk.content],
                    metadatas=[{
                        "url": page_data["url"], 
                        "title": page_data["title"],
                        "source_type": "page", 
                        "chunk_id": chunk.chunk_id
                    }],
                    ids=[chunk_id]
                )
                indexed_count += 1
                
            logger.info(f"Indexed: {page_data.get('title', 'Untitled')[:50]}")
            
        except Exception as e:
            logger.error(f"Error indexing {filepath}: {e}")

    counts = chroma.count_documents()
    logger.info("=" * 40)
    logger.info("Indexing Complete!")
    logger.info(f"Total chunks indexed: {indexed_count}")
    logger.info(f"Total in DB: pages={counts['pages']}, docs={counts['documents']}")
    logger.info("=" * 40)


if __name__ == "__main__":
    main()
