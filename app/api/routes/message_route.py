import logging

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from app.repository.memory_repository import MemoryRepository
from app.db.database import get_db
from app.repository.conversation_repository import ConversationRepository
from app.services.chat_service import ChatService
from app.schemas.message import MessageCreate, MessageResponse


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1/conversations/{conversation_id}/messages",
    tags=["Messages"]
)


def get_chat_service(
    db: AsyncSession = Depends(get_db)
):
    repository = ConversationRepository(db)

    # The Ollama client will be injected through the route.
    return repository


@router.post("/", response_model=MessageResponse, status_code=201)
async def send_message(
    conversation_id: str,
    payload: MessageCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    repository: ConversationRepository = Depends(get_chat_service)
):
    memory_repository = MemoryRepository(db) 
    chat_service = ChatService(
        ollama_client=request.app.state.ollama_client,
        conversation_repository=repository,
        memory_repository=memory_repository

    )

    try:
        return await chat_service.generate_response(
            conversation_id=conversation_id,
            message=payload.message
        )

    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))

    except Exception:
        logger.exception("KAREN message generation failed")
        raise HTTPException(
            status_code=502,
            detail="KAREN could not generate a response."
        )


@router.get("/", response_model=list[MessageResponse])
async def get_messages(
    conversation_id: str,
    repository: ConversationRepository = Depends(get_chat_service)
):

    conversation = await repository.get_conversation(conversation_id)

    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found")

    return await repository.get_messages(conversation_id)