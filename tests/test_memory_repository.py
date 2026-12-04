
import pytest

from app.repository.memory_repository import MemoryRepository


@pytest.mark.asyncio
async def test_save_memory(db_session):
    repository = MemoryRepository(db_session)

    memory = await repository.save_memory(
        "My name is Rohan",
        "personal"
    )

    assert memory.id is not None
    assert memory.content == "My name is Rohan"
    assert memory.category == "personal"


@pytest.mark.asyncio
async def test_get_all_memories(db_session):
    repository = MemoryRepository(db_session)

    await repository.save_memory("My name is Rohan", "personal")
    await repository.save_memory("I am building KAREN", "project")

    memories = await repository.get_all_memories()

    assert len(memories) == 2


@pytest.mark.asyncio
async def test_update_memory(db_session):
    repository = MemoryRepository(db_session)

    memory = await repository.save_memory(
        "I use Python",
        "general"
    )

    updated = await repository.update_memory(
        memory.id,
        content="I use Python 3.11"
    )

    assert updated.content == "I use Python 3.11"


@pytest.mark.asyncio
async def test_delete_memory(db_session):
    repository = MemoryRepository(db_session)

    memory = await repository.save_memory(
        "Temporary memory",
        "general"
    )

    deleted = await repository.delete_memory(memory.id)

    assert deleted is True
    assert await repository.get_all_memories() == []


@pytest.mark.asyncio
async def test_update_nonexistent_memory(db_session):
    repository = MemoryRepository(db_session)

    result = await repository.update_memory(999, content="Updated")

    assert result is None


@pytest.mark.asyncio
async def test_delete_nonexistent_memory(db_session):
    repository = MemoryRepository(db_session)

    result = await repository.delete_memory(999)

    assert result is False
