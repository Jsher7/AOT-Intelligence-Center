"""FastAPI application entry point."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
from app.config import get_settings
from app.routers import chat, upload, voice, crawl, health

logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting AOT Intelligence Center...")
    settings.ensure_directories()

    from app.services.embedding_service import get_embedding_service
    try:
        embedder = get_embedding_service()
        embedder.embed_text("test")
        logger.info("Embedding model loaded")
    except Exception as e:
        logger.warning(f"Could not preload embedding model: {e}")

    from app.core.scheduler import get_scheduler
    try:
        scheduler = get_scheduler()
        scheduler.start()
    except Exception as e:
        logger.warning(f"Could not start scheduler: {e}")

    yield

    logger.info("Shutting down AOT Intelligence Center...")
    try:
        from app.core.scheduler import get_scheduler
        get_scheduler().stop()
    except Exception:
        pass


app = FastAPI(
    title="AOT Intelligence Center API",
    description="The official AI-driven knowledge gateway for Academy of Technology (AOT).",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(chat.router, prefix="/api")
app.include_router(upload.router, prefix="/api")
app.include_router(voice.router, prefix="/api")
app.include_router(crawl.router, prefix="/api")


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(status_code=500,
                        content={"error": "Internal server error", "detail": str(exc)})


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.api_host,
                port=settings.api_port, reload=settings.api_reload)
