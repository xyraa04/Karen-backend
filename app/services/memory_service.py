from app.db.models import Memory
from app.repository.memory_repository import MemoryRepository

class MemoryService:
    def __init__(self, memory_repository: MemoryRepository):
        self.memory_repository = memory_repository

    async def remember(
            self,
            content: str,
            category: str = "general"
    ) -> Memory:
        content = content.strip()
        category = category.strip().lower()

        if not content:
            raise ValueError("Memory content cannot be empty.")
        
        if not category:
            raise ValueError("Memory Category cannot empty.")
        
        return await self.memory_repository.save_memory(
            content=content,
            category=category
        )
        
            
    async def get_memories(self) -> list[Memory]:
        return await self.memory_repository.get_all_memories()
    
    async def update_memory(
            self,
            memory_id: int,
            content: str | None = None,
            category: str | None = None
    ) -> Memory | None:
        if content is not None:
            content = content.strip()

            if not content:
                raise ValueError("Memory content cannot be empty.")
            
        if category is not None:
            category = category.strip().lower()

            if not category:
                raise ValueError("Memory category cannot be empty")
        return await self.memory_repository.update_memory(
            memory_id=memory_id,
            content=content,
            category=category
        )
    
    async def forget(self, memory_id: int) -> bool:
        return await self.memory_repository.delete_memory(memory_id)
    