
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Memory


class MemoryRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def save_memory(
        self,
        content: str,
        category: str = "general"
    ) -> Memory:

        memory = Memory(
            content=content,
            category=category
        )

        self.session.add(memory)
        await self.session.commit()
        await self.session.refresh(memory)

        return memory

    async def get_all_memories(self) -> list[Memory]:

        statement = (
            select(Memory)
            .order_by(Memory.created_at.asc(), Memory.id.asc())
        )

        result = await self.session.execute(statement)

        return list(result.scalars().all())

    async def update_memory(
        self,
        memory_id: int,
        content: str | None = None,
        category: str | None = None
    ) -> Memory | None:

        statement = select(Memory).where(
            Memory.id == memory_id
        )

        result = await self.session.execute(statement)
        memory = result.scalar_one_or_none()

        if memory is None:
            return None

        if content is not None:
            memory.content = content

        if category is not None:
            memory.category = category

        await self.session.commit()
        await self.session.refresh(memory)

        return memory

    async def delete_memory(self, memory_id: int) -> bool:

        statement = select(Memory).where(
            Memory.id == memory_id
        )

        result = await self.session.execute(statement)
        memory = result.scalar_one_or_none()

        if memory is None:
            return False

        await self.session.delete(memory)
        await self.session.commit()

        return True
