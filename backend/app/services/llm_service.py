"""LLM service backed by a local Ollama server."""
from typing import List, Optional, Generator
import base64
import json
import logging

import requests

from app.config import get_settings
from app.core.prompts import SYSTEM_PROMPT

logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self):
        self.settings = get_settings()
        self._model_name = self.settings.ollama_model
        self._vision_model = self.settings.ollama_vision_model
        self._base_url = self.settings.ollama_base_url.rstrip("/")
        self._timeout = self.settings.ollama_timeout_seconds

    def _build_system(self, prompt: str, context: str, system_prompt: Optional[str],
                      language: Optional[str]) -> str:
        if system_prompt:
            base = system_prompt
        else:
            lang_label = {
                "en": "English",
                "hi": "Hindi (Devanagari script)",
                "bn": "Bengali (Bangla script)",
            }.get(language or "en", "English")
            base = SYSTEM_PROMPT.format(
                context=context,
                question=prompt,
                response_language=lang_label,
            )
        # qwen3 family: append /no_think to skip CPU-expensive chain-of-thought.
        if "qwen3" in self._model_name.lower():
            base = base + "\n\n/no_think"
        return base

    def generate(self, prompt: str, context: str = "",
                 system_prompt: Optional[str] = None,
                 stream: bool = False,
                 language: Optional[str] = None):
        system = self._build_system(prompt, context, system_prompt, language)
        if stream:
            return self._generate_stream(prompt, system)
        try:
            resp = requests.post(
                f"{self._base_url}/api/chat",
                json={
                    "model": self._model_name,
                    "stream": False,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": prompt},
                    ],
                    "options": {"temperature": 0.3},
                },
                timeout=self._timeout,
            )
            resp.raise_for_status()
            data = resp.json()
            return data.get("message", {}).get("content", "").strip()
        except Exception as e:
            logger.error(f"Ollama generation error: {e}")
            raise

    def _generate_stream(self, prompt: str,
                         system_prompt: str) -> Generator[str, None, None]:
        try:
            with requests.post(
                f"{self._base_url}/api/chat",
                json={
                    "model": self._model_name,
                    "stream": True,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt},
                    ],
                    "options": {"temperature": 0.3},
                },
                stream=True,
                timeout=self._timeout,
            ) as resp:
                resp.raise_for_status()
                for line in resp.iter_lines():
                    if not line:
                        continue
                    chunk = json.loads(line.decode("utf-8"))
                    piece = chunk.get("message", {}).get("content", "")
                    if piece:
                        yield piece
                    if chunk.get("done"):
                        break
        except Exception as e:
            logger.error(f"Ollama streaming error: {e}")
            yield f"Error: {str(e)}"

    def analyze_image(self, image_path: str,
                      prompt: str = "Describe this image in detail.") -> str:
        try:
            with open(image_path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("utf-8")
            resp = requests.post(
                f"{self._base_url}/api/generate",
                json={
                    "model": self._vision_model,
                    "prompt": prompt,
                    "images": [b64],
                    "stream": False,
                },
                timeout=self._timeout,
            )
            resp.raise_for_status()
            return resp.json().get("response", "").strip()
        except Exception as e:
            logger.error(f"Ollama vision error: {e}")
            raise

    def check_model_available(self, model_name: Optional[str] = None) -> bool:
        try:
            target = model_name or self._model_name
            resp = requests.get(f"{self._base_url}/api/tags", timeout=10)
            resp.raise_for_status()
            names = [m.get("name", "") for m in resp.json().get("models", [])]
            return any(n == target or n.startswith(f"{target}:") for n in names)
        except Exception as e:
            logger.error(f"Ollama availability check failed: {e}")
            return False

    def list_models(self) -> List[str]:
        try:
            resp = requests.get(f"{self._base_url}/api/tags", timeout=10)
            resp.raise_for_status()
            return [m.get("name", "") for m in resp.json().get("models", [])]
        except Exception:
            return []


_llm_service: Optional[LLMService] = None


def get_llm_service() -> LLMService:
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service
