"""LLM service for text generation using Google Gemini / Free APIs."""
from typing import List, Optional, Generator
import google.generativeai as genai
from app.config import get_settings
from app.core.prompts import SYSTEM_PROMPT
import logging

logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self):
        self.settings = get_settings()
        self._model_name = self.settings.gemini_model
        self._vision_model = self.settings.gemini_vision_model
        genai.configure(api_key=self.settings.gemini_api_key)

    def generate(self, prompt: str, context: str = "",
                 system_prompt: str = None, stream: bool = False):
        system = system_prompt or SYSTEM_PROMPT.format(context=context, question=prompt)
        try:
            model = genai.GenerativeModel(self._model_name, system_instruction=system)
            if stream:
                return self._generate_stream(prompt, model)
            
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            logger.error(f"LLM generation error: {e}")
            raise

    def _generate_stream(self, prompt: str, model: genai.GenerativeModel) -> Generator[str, None, None]:
        try:
            response = model.generate_content(prompt, stream=True)
            for chunk in response:
                if chunk.text:
                    yield chunk.text
        except Exception as e:
            logger.error(f"Streaming error: {e}")
            yield f"Error: {str(e)}"

    def analyze_image(self, image_path: str,
                      prompt: str = "Describe this image in detail.") -> str:
        try:
            model = genai.GenerativeModel(self._vision_model)
            import PIL.Image
            img = PIL.Image.open(image_path)
            response = model.generate_content([prompt, img])
            return response.text
        except Exception as e:
            logger.error(f"Vision analysis error: {e}")
            raise

    def check_model_available(self, model_name: str = None) -> bool:
        try:
            models = [m.name for m in genai.list_models()]
            target = f"models/{model_name or self._model_name}"
            return target in models
        except Exception as e:
            logger.error(f"Availability check failed: {e}")
            return False

    def list_models(self) -> List[str]:
        try:
            return [m.name for m in genai.list_models()]
        except Exception:
            return []


_llm_service: Optional[LLMService] = None


def get_llm_service() -> LLMService:
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service
