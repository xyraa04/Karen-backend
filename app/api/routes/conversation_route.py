from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.repository.conversation_repository import ConversationRepository
from app.services.conversation_service import ConversationService
from app.schemas.conversation import (
    ConversationCreate,
    ConversationResponse
)


router = APIRouter(
    prefix="/api/v1/conversations",
    tags=["Conversations"]
)


def get_conversation_service(
    db: AsyncSession = Depends(get_db)
):
    repository = ConversationRepository(db)
    return ConversationService(repository)


@router.post("/", response_model=ConversationResponse, status_code=201)
async def create_conversation(
    payload: ConversationCreate,
    service: ConversationService = Depends(get_conversation_service)
):
    return await service.create_conversation(payload.title)


@router.get("/", response_model=list[ConversationResponse])
async def get_conversations(
    service: ConversationService = Depends(get_conversation_service)
):
    return await service.get_all_conversations()


@router.get("/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: str,
    service: ConversationService = Depends(get_conversation_service)
):
    conversation = await service.get_conversation(conversation_id)

    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found")

    return conversation


@router.delete("/{conversation_id}", status_code=204)
async def delete_conversation(
    conversation_id: str,
    service: ConversationService = Depends(get_conversation_service)
):
    deleted = await service.delete_conversation(conversation_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="Conversation not found")

    return None