from app.ai.ollama_client import OllamaClient
from app.core.prompts import KAREN_SYSTEM_PROMPT

class ChatService:

    # contructor
    def __init__(self, ollama_client: OllamaClient):
        self.ollama_client = ollama_client


    async def generate_response(self, messages: list[dict]) -> str:
        conversation = [
            {
                "role": "system",
                "content": KAREN_SYSTEM_PROMPT
            },
            *messages
        ]

        response = await self.ollama_client(
            conversation
        )
        return conversation
    