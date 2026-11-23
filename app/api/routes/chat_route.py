import logging

from fastapi import APIRouter, HTTPException, Request

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import ChatService

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


@router.post("/", response_model=ChatResponse)
async def chat(payload: ChatRequest, request: Request):

    ollama_client = request.app.state.ollama_client

    chat_service = ChatService(ollama_client)

    messages = [
        message.model_dump()
        for message in payload.messages
    ]

    try:
        reply = await chat_service.generate_response(messages)

        return ChatResponse(reply=reply)

    except Exception:
        logger.exception("KAREN response generation failed")

        raise HTTPException(
            status_code=502,
            detail="KAREN could not generate a response."
        )