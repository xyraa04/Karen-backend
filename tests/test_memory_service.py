
import pytest

from app.repository.memory_repository import MemoryRepository
from app.services.memory_service import MemoryService


@pytest.mark.asyncio
async def test_remember(db_session):
    repository = MemoryRepository(db_session)
    service = MemoryService(repository)

    memory = await service.remember(
        "My name is Rohan",
        "PERSONAL"
    )

    assert memory.content == "My name is Rohan"
    assert memory.category == "personal"


@pytest.mark.asyncio
async def test_remember_rejects_empty_content(db_session):
    service = MemoryService(MemoryRepository(db_session))

    with pytest.raises(ValueError):
        await service.remember("   ")


@pytest.mark.asyncio
async def test_remember_rejects_empty_category(db_session):
    service = MemoryService(MemoryRepository(db_session))

    with pytest.raises(ValueError):
        await service.remember("My name is Rohan", "   ")


@pytest.mark.asyncio
async def test_get_memories(db_session):
    service = MemoryService(MemoryRepository(db_session))

    await service.remember("My name is Rohan", "personal")
    await service.remember("I am building KAREN", "project")

    memories = await service.get_memories()

    assert len(memories) == 2


@pytest.mark.asyncio
async def test_update_memory(db_session):
    service = MemoryService(MemoryRepository(db_session))

    memory = await service.remember("I use Python", "general")

    updated = await service.update_memory(
        memory.id,
        content="I use Python 3.11"
    )

    assert updated.content == "I use Python 3.11"


@pytest.mark.asyncio
async def test_forget_memory(db_session):
    service = MemoryService(MemoryRepository(db_session))

    memory = await service.remember("Temporary memory")

    deleted = await service.forget(memory.id)

    assert deleted is True
    assert await service.get_memories() == []
