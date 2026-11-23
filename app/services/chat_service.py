
from app.ai.ollama_client import OllamaClient
from app.core.prompts import KAREN_SYSTEM_PROMPT
from app.repository.conversation_repository import ConversationRepository
from app.db.models import Message
class ChatService:

    def __init__(
        self,
        ollama_client: OllamaClient,
        conversation_repository: ConversationRepository
    ):
        self.ollama_client = ollama_client
        self.conversation_repository = conversation_repository

    async def generate_response(
    self,
    conversation_id: str,
    message: str
    ) -> Message:

        conversation = await self.conversation_repository.get_conversation(
            conversation_id
    )

        if conversation is None:
            raise ValueError("Conversation not found")

        await self.conversation_repository.save_message(
            conversation_id,
            "user",
            message
        )

        history = await self.conversation_repository.get_messages(
            conversation_id
        )

        messages = [
        {
            "role": item.role,
            "content": item.content
        }
        for item in history[-20:]
        ]

        conversation_messages = [
        {
            "role": "system",
            "content": KAREN_SYSTEM_PROMPT
        },
        *messages
        ]

        reply = await self.ollama_client.generate_response(
            conversation_messages
        )

        assistant_message = await self.conversation_repository.save_message(
            conversation_id,
            "assistant",
            reply
        )

        return assistant_message