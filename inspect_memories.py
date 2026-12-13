import asyncio

from app.db.database import AsyncSessionLocal
from app.repository.memory_repository import MemoryRepository


async def main():
    async with AsyncSessionLocal() as session:
        repository = MemoryRepository(session)
        memories = await repository.get_all_memories()

        for memory in memories:
            print(
                f"ID: {memory.id} | "
                f"Category: {memory.category} | "
                f"Content: {memory.content}"
            )


if __name__ == "__main__":
    asyncio.run(main())