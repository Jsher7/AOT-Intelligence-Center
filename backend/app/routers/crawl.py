"""Crawler management router."""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.models.schemas import CrawlStatus, CrawlTriggerResponse
from app.services.crawler_service import get_crawler
from app.core.database import get_chroma_manager
from app.utils.text_processor import get_text_processor
from app.config import get_settings
from datetime import datetime
import logging
import json
import os

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/crawl", tags=["crawler"])


@router.get("/status", response_model=CrawlStatus)
async def get_crawl_status():
    crawler = get_crawler()
    status = crawler.get_status()
    from app.core.scheduler import get_scheduler
    next_run = get_scheduler().get_next_run_time()
    return CrawlStatus(
        is_running=status["is_running"],
        pages_crawled=status["pages_crawled"],
        documents_found=status["documents_found"],
        errors=status.get("errors", []),
        started_at=status.get("started_at"),
        completed_at=status.get("completed_at"),
        next_scheduled=next_run
    )


@router.post("/trigger", response_model=CrawlTriggerResponse)
async def trigger_crawl(background_tasks: BackgroundTasks):
    crawler = get_crawler()
    if crawler.is_running:
        raise HTTPException(status_code=409, detail="Crawler is already running")
    background_tasks.add_task(run_crawl_and_index)
    return CrawlTriggerResponse(
        message="Crawl started in background",
        status=CrawlStatus(is_running=True, pages_crawled=0, documents_found=0,
                           errors=[], started_at=datetime.now())
    )


async def run_crawl_and_index():
    crawler = get_crawler()
    chroma = get_chroma_manager()
    text_processor = get_text_processor()
    settings = get_settings()

    try:
        await crawler.crawl_website()

        crawled_dir = settings.crawled_pages_dir
        for filename in os.listdir(crawled_dir):
            if not filename.endswith('.json'):
                continue
            filepath = os.path.join(crawled_dir, filename)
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
            except Exception as e:
                logger.error(f"Error indexing {filename}: {e}")

        docs_dir = settings.documents_dir
        for filename in os.listdir(docs_dir):
            filepath = os.path.join(docs_dir, filename)
            ext = os.path.splitext(filename)[1].lower()
            try:
                if ext == '.pdf':
                    from app.utils.pdf_extractor import get_pdf_extractor
                    result = get_pdf_extractor().extract_text(filepath)
                    chunks = text_processor.chunk_text(result["text"])
                    for chunk in chunks:
                        chroma.add_document(
                            collection_type="docs",
                            documents=[chunk.content],
                            metadatas=[{"url": filepath,
                                        "title": result["metadata"]["title"] or filename,
                                        "source_type": "pdf"}],
                            ids=[f"{filename}_{chunk.chunk_id}"]
                        )
                elif ext in ['.docx', '.doc']:
                    from app.utils.docx_extractor import get_docx_extractor
                    result = get_docx_extractor().extract_text(filepath)
                    chunks = text_processor.chunk_text(result["text"])
                    for chunk in chunks:
                        chroma.add_document(
                            collection_type="docs",
                            documents=[chunk.content],
                            metadatas=[{"url": filepath,
                                        "title": result["metadata"]["title"] or filename,
                                        "source_type": "docx"}],
                            ids=[f"{filename}_{chunk.chunk_id}"]
                        )
            except Exception as e:
                logger.error(f"Error indexing doc {filename}: {e}")
    except Exception as e:
        logger.error(f"Crawl and index error: {e}")


@router.get("/count")
async def get_document_count():
    counts = get_chroma_manager().count_documents()
    return {"pages": counts["pages"], "documents": counts["documents"],
            "total": counts["pages"] + counts["documents"]}
