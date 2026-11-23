
import logging

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.schemas.chat import ChatRequest, ChatResponse
from app.repository.conversation_repository import ConversationRepository
from app.services.chat_service import ChatService


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


@router.post("/", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    request: Request,
    db: AsyncSession = Depends(get_db)
):

    ollama_client = request.app.state.ollama_client

    repository = ConversationRepository(db)

    chat_service = ChatService(
        ollama_client,
        repository
    )

    try:
        conversation_id, reply = await chat_service.generate_response(
            message=payload.message,
            conversation_id=payload.conversation_id
        )

        return ChatResponse(
            conversation_id=conversation_id,
            reply=reply
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except Exception:
        logger.exception("KAREN response generation failed")

        raise HTTPException(
            status_code=502,
            detail="KAREN could not generate a response."
        )
