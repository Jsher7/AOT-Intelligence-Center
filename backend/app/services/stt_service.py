"""Speech-to-Text service using local Whisper model."""
import os
import whisper
from typing import Optional
import logging
import tempfile
from app.config import get_settings

logger = logging.getLogger(__name__)


class STTService:
    def __init__(self):
        self.settings = get_settings()
        self._model = None

    @property
    def model(self):
        if self._model is None:
            logger.info(f"Loading Whisper model: {self.settings.whisper_model}")
            self._model = whisper.load_model(self.settings.whisper_model)
        return self._model

    def transcribe(self, audio_path: str, language: Optional[str] = None) -> dict:
        """Transcribe audio. If language is None, Whisper auto-detects.
        Supported here: 'en', 'hi', 'bn' (Whisper handles all three natively)."""
        try:
            kwargs = {"fp16": False}
            if language:
                kwargs["language"] = language
            result = self.model.transcribe(audio_path, **kwargs)
            return {
                "text": result["text"].strip(),
                "language": result.get("language", language or "en"),
                "confidence": self._calculate_confidence(result)
            }
        except Exception as e:
            logger.error(f"Transcription error: {e}")
            return {"text": "", "language": language or "en", "confidence": 0.0}

    def _calculate_confidence(self, result: dict) -> float:
        segments = result.get("segments", [])
        if not segments:
            return 0.5
        confidences = [1.0 - seg.get("no_speech_prob", 0.5) for seg in segments]
        return sum(confidences) / len(confidences)

    def transcribe_from_bytes(self, audio_bytes: bytes,
                               file_extension: str = ".webm",
                               language: Optional[str] = None) -> dict:
        with tempfile.NamedTemporaryFile(suffix=file_extension, delete=False) as temp:
            temp.write(audio_bytes)
            temp_path = temp.name
        try:
            return self.transcribe(temp_path, language=language)
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)


_stt_service: Optional[STTService] = None


def get_stt_service() -> STTService:
    global _stt_service
    if _stt_service is None:
        _stt_service = STTService()
    return _stt_service
