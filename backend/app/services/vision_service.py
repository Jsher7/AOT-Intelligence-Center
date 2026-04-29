"""Vision service for image/document analysis using LLaVA."""
import os
from typing import Optional
from PIL import Image
from app.services.llm_service import get_llm_service
from app.config import get_settings
import logging

logger = logging.getLogger(__name__)


class VisionService:
    def __init__(self):
        self.settings = get_settings()
        self.llm = get_llm_service()

    def analyze_image(self, image_path: str,
                      query: str = "Describe this image in detail.") -> str:
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")
        try:
            with Image.open(image_path) as img:
                if img.mode not in ('RGB', 'L'):
                    img = img.convert('RGB')
                    img.save(image_path)
            return self.llm.analyze_image(image_path, query)
        except Exception as e:
            logger.error(f"Image analysis error: {e}")
            raise

    def analyze_document_image(self, image_path: str,
                                question: str = "What information does this document contain?") -> dict:
        prompt = f"""You are analyzing a document that may be related to the Academy of Technology (AOT).
Please:
1. Identify the document type (notice, syllabus, fee structure, etc.)
2. Extract all visible text and information
3. Summarize the key points
4. Answer the user's question

User's question: {question}

Provide a structured response."""
        analysis = self.llm.analyze_image(image_path, prompt)
        return {"analysis": analysis, "confidence": 0.85}

    def is_valid_image(self, file_path: str) -> bool:
        try:
            with Image.open(file_path) as img:
                img.verify()
            return True
        except Exception:
            return False


_vision_service: Optional[VisionService] = None


def get_vision_service() -> VisionService:
    global _vision_service
    if _vision_service is None:
        _vision_service = VisionService()
    return _vision_service
