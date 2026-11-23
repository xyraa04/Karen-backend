
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import Conversation, Message


class ConversationRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_conversation(self) -> Conversation:

        conversation = Conversation()

        self.session.add(conversation)
        await self.session.commit()

        # Reload the conversation with its messages.
        return await self.get_conversation(conversation.id)

    async def save_message(
        self,
        conversation_id: str,
        role: str,
        content: str
    ) -> Message:

        message = Message(
            conversation_id=conversation_id,
            role=role,
            content=content
        )

        self.session.add(message)

        await self.session.commit()
        await self.session.refresh(message)

        return message

    async def get_conversation(
        self,
        conversation_id: str
    ) -> Conversation | None:

        statement = (
            select(Conversation)
            .options(
                selectinload(Conversation.messages)
            )
            .where(Conversation.id == conversation_id)
        )

        result = await self.session.execute(statement)

        return result.scalar_one_or_none()

    async def get_all_conversations(self) -> list[Conversation]:

        statement = (
            select(Conversation)
            .order_by(Conversation.updated_at.desc())
        )

        result = await self.session.execute(statement)

        return list(result.scalars().all())


    async def delete_conversation(
        self,
        conversation_id: str
    )    -> bool:

        conversation = await self.get_conversation(conversation_id)

        if conversation is None:
            return False

        await self.session.delete(conversation)
        await self.session.commit()

        return True
    


    async def get_messages(
    self,
    conversation_id: str
    ) -> list[Message]:

        statement = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.asc(), Message.id.asc())
        )

        result = await self.session.execute(statement)

        return list(result.scalars().all())