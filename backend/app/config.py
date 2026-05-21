"""
Configuration management using Pydantic Settings.
"""
from pydantic_settings import BaseSettings
from pydantic import Field
from functools import lru_cache
import os


class Settings(BaseSettings):
    # Local LLM via Ollama
    ollama_base_url: str = Field(default="http://localhost:11434", env="OLLAMA_BASE_URL")
    ollama_model: str = Field(default="qwen2.5:3b-instruct", env="OLLAMA_MODEL")
    ollama_vision_model: str = Field(default="llava:7b", env="OLLAMA_VISION_MODEL")
    ollama_timeout_seconds: int = Field(default=300, env="OLLAMA_TIMEOUT_SECONDS")

    # Multilingual embedder (English + Hindi + Bengali). Small enough for 8GB RAM.
    embedding_model: str = Field(default="intfloat/multilingual-e5-small", env="EMBEDDING_MODEL")

    chroma_persist_dir: str = Field(default="./data/chromadb", env="CHROMA_PERSIST_DIR")
    chroma_collection_pages: str = Field(default="aot_pages", env="CHROMA_COLLECTION_PAGES")
    chroma_collection_docs: str = Field(default="aot_documents", env="CHROMA_COLLECTION_DOCS")

    aot_base_url: str = Field(default="https://aot.edu.in", env="AOT_BASE_URL")
    aot_sitemap_url: str = Field(default="https://aot.edu.in/wp-sitemap.xml", env="AOT_SITEMAP_URL")

    crawl_delay_seconds: int = Field(default=2, env="CRAWL_DELAY_SECONDS")
    crawl_max_depth: int = Field(default=3, env="CRAWL_MAX_DEPTH")
    crawl_max_pages: int = Field(default=2000, env="CRAWL_MAX_PAGES")

    max_upload_size_mb: int = Field(default=20, env="MAX_UPLOAD_SIZE_MB")
    upload_dir: str = Field(default="./data/uploads", env="UPLOAD_DIR")

    crawl_schedule_hour: int = Field(default=3, env="CRAWL_SCHEDULE_HOUR")

    api_host: str = Field(default="0.0.0.0", env="API_HOST")
    api_port: int = Field(default=8000, env="API_PORT")
    api_reload: bool = Field(default=True, env="API_RELOAD")

    whisper_model: str = Field(default="small", env="WHISPER_MODEL")

    @property
    def base_dir(self) -> str:
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    @property
    def data_dir(self) -> str:
        return os.path.join(self.base_dir, "data")

    @property
    def crawled_pages_dir(self) -> str:
        return os.path.join(self.data_dir, "crawled_pages")

    @property
    def documents_dir(self) -> str:
        return os.path.join(self.data_dir, "documents")

    def ensure_directories(self) -> None:
        dirs = [
            self.data_dir,
            self.chroma_persist_dir,
            self.crawled_pages_dir,
            self.documents_dir,
            self.upload_dir,
        ]
        for d in dirs:
            os.makedirs(d, exist_ok=True)

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    settings = Settings()
    settings.ensure_directories()
    return settings
