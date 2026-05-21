"""Chat API router."""
from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
from app.models.schemas import ChatRequest, ChatResponse
from app.services.rag_service import get_rag_service
from app.services.domain_guard import get_domain_guard
from app.utils.language import detect_language
import logging
import json


_LANG_LABEL = {
    "en": "English",
    "hi": "Hindi (Devanagari script)",
    "bn": "Bengali (Bangla script)",
}

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        rag = get_rag_service()
        guard = get_domain_guard()

        if guard.is_greeting(request.message):
            return ChatResponse(message=guard.get_greeting_response(request.message),
                                sources=[],
                                session_id=request.session_id or "default")

        is_related, rejection = guard.enforce_domain(request.message)
        if not is_related:
            return ChatResponse(message=rejection, sources=[],
                                session_id=request.session_id or "default")

        response, sources = rag.chat(request.message)
        return ChatResponse(message=response, sources=sources,
                            session_id=request.session_id or "default")
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stream")
async def chat_stream(request: ChatRequest):
    rag = get_rag_service()
    guard = get_domain_guard()

    if guard.is_greeting(request.message):
        async def greeting_stream():
            yield f"data: {json.dumps({'chunk': guard.get_greeting_response(request.message), 'is_final': True})}\n\n"
        return StreamingResponse(greeting_stream(), media_type="text/event-stream")

    is_related, rejection = guard.enforce_domain(request.message)
    if not is_related:
        async def rejection_stream():
            yield f"data: {json.dumps({'chunk': rejection, 'is_final': True})}\n\n"
        return StreamingResponse(rejection_stream(), media_type="text/event-stream")

    context, sources = rag.retrieve(request.message)
    lang = detect_language(request.message)

    async def generate():
        from app.core.prompts import SYSTEM_PROMPT
        system = SYSTEM_PROMPT.format(
            context=context,
            question=request.message,
            response_language=_LANG_LABEL.get(lang, "English"),
        )
        for chunk in rag.llm._generate_stream(request.message, system):
            yield f"data: {json.dumps({'chunk': chunk, 'is_final': False})}\n\n"
        sources_data = [{"title": s.title, "url": s.url} for s in sources]
        yield f"data: {json.dumps({'chunk': '', 'is_final': True, 'sources': sources_data})}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")


@router.websocket("/ws")
async def websocket_chat(websocket: WebSocket):
    await websocket.accept()
    rag = get_rag_service()
    guard = get_domain_guard()
    try:
        while True:
            data = await websocket.receive_text()
            request = json.loads(data)
            message = request.get("message", "")

            if guard.is_greeting(message):
                await websocket.send_json({"chunk": guard.get_greeting_response(message), "is_final": True})
                continue

            is_related, rejection = guard.enforce_domain(message)
            if not is_related:
                await websocket.send_json({"chunk": rejection, "is_final": True})
                continue

            context, sources = rag.retrieve(message)
            lang = detect_language(message)
            from app.core.prompts import SYSTEM_PROMPT
            system = SYSTEM_PROMPT.format(
                context=context, question=message,
                response_language=_LANG_LABEL.get(lang, "English"),
            )

            for chunk in rag.llm._generate_stream(message, system):
                await websocket.send_json({"chunk": chunk, "is_final": False})

            sources_data = [{"title": s.title, "url": s.url} for s in sources]
            await websocket.send_json({"chunk": "", "is_final": True, "sources": sources_data})

    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        await websocket.close()
