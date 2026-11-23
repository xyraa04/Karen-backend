from ollama import AsyncClient

from app.core.config import settings
class OllamaClient:
    def __init__(self):
        self.client = AsyncClient(
            host=settings.OLLAMA_BASE_URL
        )

        self.model = settings.OLLAMA_MODEL

    async def generate_response(self, message: list[dict]) ->str:
        response = await self.client.chat(
            model=self.model,
            messages=message
        )

        return response.message.content
    
    async def close(self):
        await self.client.close()
        

    async def check_connection(self) -> bool:

        await self.client.list()
        return True