"""
Pydantic models for request and response schemas.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class SourceType(str, Enum):
    PAGE = "page"
    PDF = "pdf"
    DOCX = "docx"
    IMAGE = "image"


class MessageType(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class ChatMessage(BaseModel):
    role: MessageType
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)
    sources: Optional[List[Dict[str, Any]]] = None
    file_attached: Optional[str] = None


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)
    session_id: Optional[str] = None
    history: Optional[List[ChatMessage]] = None
    file_path: Optional[str] = None


class SourceReference(BaseModel):
    title: str
    url: str
    source_type: SourceType
    relevance_score: float
    excerpt: Optional[str] = None


class ChatResponse(BaseModel):
    message: str
    sources: List[SourceReference] = []
    session_id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    is_streaming: bool = False


class StreamingChunk(BaseModel):
    chunk: str
    is_final: bool = False
    sources: Optional[List[SourceReference]] = None


class UploadResponse(BaseModel):
    file_id: str
    filename: str
    file_type: str
    file_size: int
    file_path: str
    message: str
    extracted_text: Optional[str] = None


class VoiceTranscribeResponse(BaseModel):
    text: str
    confidence: float
    duration_seconds: float
    language: str = "en"


class CrawlStatus(BaseModel):
    is_running: bool
    pages_crawled: int
    documents_found: int
    errors: List[str] = []
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    next_scheduled: Optional[datetime] = None


class CrawlTriggerResponse(BaseModel):
    message: str
    status: CrawlStatus


class CrawlResult(BaseModel):
    url: str
    title: str
    content: str
    source_type: SourceType = SourceType.PAGE
    links_found: int = 0
    depth: int = 0
    timestamp: datetime = Field(default_factory=datetime.now)


class HealthResponse(BaseModel):
    status: str
    version: str = "1.0.0"
    ollama_connected: bool
    chromadb_connected: bool
    models_loaded: List[str]
    documents_indexed: int
    uptime_seconds: float


class DomainCheckResult(BaseModel):
    is_aot_related: bool
    confidence: float
    matched_keywords: List[str] = []
    rejection_message: Optional[str] = None
