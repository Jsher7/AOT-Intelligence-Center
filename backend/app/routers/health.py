"""Health check and system status router."""
from fastapi import APIRouter
from app.models.schemas import HealthResponse
from app.core.database import get_chroma_manager
from app.services.llm_service import get_llm_service
from app.config import get_settings
import time

router = APIRouter(tags=["health"])
start_time = time.time()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    settings = get_settings()
    chroma = get_chroma_manager()
    chroma_healthy = chroma.health_check()
    llm = get_llm_service()
    llm_models = llm.list_models()
    ollama_connected = len(llm_models) > 0
    models_loaded = []
    if ollama_connected:
        if settings.ollama_model.split(":")[0] in str(llm_models):
            models_loaded.append(settings.ollama_model)
        if settings.ollama_vision_model.split(":")[0] in str(llm_models):
            models_loaded.append(settings.ollama_vision_model)
    try:
        counts = chroma.count_documents()
        total_docs = counts["pages"] + counts["documents"]
    except Exception:
        total_docs = 0

    return HealthResponse(
        status="healthy" if chroma_healthy and ollama_connected else "degraded",
        ollama_connected=ollama_connected,
        chromadb_connected=chroma_healthy,
        models_loaded=models_loaded,
        documents_indexed=total_docs,
        uptime_seconds=time.time() - start_time
    )


@router.get("/")
async def root():
    return {"name": "AOT Intelligence Center API", "version": "1.0.0",
            "status": "running", "docs": "/docs"}
