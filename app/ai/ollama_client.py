
from ollama import AsyncClient

from app.core.config import settings


class OllamaClient:

    def __init__(self):
        self.client = AsyncClient(
            host=settings.OLLAMA_BASE_URL
        )

        self.model = settings.OLLAMA_MODEL

    async def generate_response(
        self,
        messages: list[dict[str, str]]
    ) -> str:

        response = await self.client.chat(
            model=self.model,
            messages=messages,
            options={
                "num_ctx": settings.OLLAMA_NUM_CTX,
                "num_predict": settings.OLLAMA_NUM_PREDICT
            }
        )

        return response.message.content

    async def close(self):
        await self.client.close()

    async def check_connection(self) -> bool:
        await self.client.list()
        return True
