from app.repository.conversation_repository import ConversationRepository


class ConversationService:

    def __init__(self, repository: ConversationRepository):
        self.repository = repository

    async def create_conversation(self, title: str | None = None):

        conversation = await self.repository.create_conversation()

        if title:
            conversation.title = title
            await self.repository.session.commit()
            await self.repository.session.refresh(conversation)

        return conversation

    async def get_all_conversations(self):

        return await self.repository.get_all_conversations()

    async def get_conversation(self, conversation_id: str):

        return await self.repository.get_conversation(conversation_id)

    async def delete_conversation(self, conversation_id: str):

        return await self.repository.delete_conversation(conversation_id)