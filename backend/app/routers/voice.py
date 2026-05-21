"""Voice transcription router."""
from typing import Optional
from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from app.models.schemas import VoiceTranscribeResponse
from app.services.stt_service import get_stt_service
import os
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/voice", tags=["voice"])


def _normalize_lang(lang: Optional[str]) -> Optional[str]:
    """Whisper supports many language codes; we only allow en/hi/bn explicitly.
    Anything else (including 'auto' or empty) becomes None = auto-detect."""
    if not lang:
        return None
    lang = lang.lower().strip()
    return lang if lang in {"en", "hi", "bn"} else None


@router.post("/transcribe", response_model=VoiceTranscribeResponse)
async def transcribe_voice(
    audio: UploadFile = File(...),
    language: Optional[str] = Form(None),
):
    stt = get_stt_service()
    audio_bytes = await audio.read()

    if len(audio_bytes) > 25 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Audio file too large. Max: 25MB")

    filename = audio.filename or "audio.webm"
    ext = os.path.splitext(filename)[1] or ".webm"

    try:
        result = stt.transcribe_from_bytes(audio_bytes, ext, language=_normalize_lang(language))
        duration_estimate = len(audio_bytes) / 16000
        return VoiceTranscribeResponse(
            text=result["text"],
            confidence=result["confidence"],
            duration_seconds=duration_estimate,
            language=result.get("language", "en"),
        )
    except Exception as e:
        logger.error(f"Transcription error: {e}")
        raise HTTPException(status_code=500, detail=f"Transcription failed: {str(e)}")


@router.post("/transcribe-and-chat")
async def transcribe_and_chat(
    audio: UploadFile = File(...),
    language: Optional[str] = Form(None),
):
    from app.routers.chat import chat
    from app.models.schemas import ChatRequest

    stt = get_stt_service()
    audio_bytes = await audio.read()
    filename = audio.filename or "audio.webm"
    ext = os.path.splitext(filename)[1] or ".webm"

    try:
        result = stt.transcribe_from_bytes(audio_bytes, ext, language=_normalize_lang(language))
        transcribed_text = result["text"]

        if not transcribed_text.strip():
            return {"error": "No speech detected", "transcription": ""}

        chat_request = ChatRequest(message=transcribed_text)
        chat_response = await chat(chat_request)

        return {
            "transcription": transcribed_text,
            "detected_language": result.get("language", "en"),
            "response": chat_response.message,
            "sources": chat_response.sources,
            "confidence": result["confidence"],
        }
    except Exception as e:
        logger.error(f"Transcribe and chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
