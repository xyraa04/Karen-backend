
from app.services.memory_extractor import MemoryExtractor
from app.services.memory_service import MemoryService


class MemoryManager:

    def __init__(
        self,
        memory_extractor: MemoryExtractor,
        memory_service: MemoryService
    ):
        self.memory_extractor = memory_extractor
        self.memory_service = memory_service

    async def process_messages(
        self,
        user_messages: list[str]
    ) -> list:

        if not user_messages:
            return []

        extracted_memories = await self.memory_extractor.extract(
            user_messages
        )

        saved_memories = []

        for memory in extracted_memories:
            saved_memory = await self.memory_service.remember(
                content=memory["content"],
                category=memory["category"]
            )

            saved_memories.append(saved_memory)

        return saved_memories
