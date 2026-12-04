
import pytest
from unittest.mock import AsyncMock

from app.services.memory_manager import MemoryManager


@pytest.fixture
def memory_extractor():
    return AsyncMock()


@pytest.fixture
def memory_service():
    return AsyncMock()


@pytest.fixture
def manager(memory_extractor, memory_service):
    return MemoryManager(memory_extractor, memory_service)


@pytest.mark.asyncio
async def test_process_messages(manager, memory_extractor, memory_service):
    memory_extractor.extract.return_value = [
        {
            "content": "The user is building KAREN.",
            "category": "projects"
        }
    ]

    memory_service.remember.return_value = "saved"

    result = await manager.process_messages(
        ["I am building KAREN."]
    )

    assert result == ["saved"]

    memory_extractor.extract.assert_awaited_once()
    memory_service.remember.assert_awaited_once_with(
        content="The user is building KAREN.",
        category="projects"
    )


@pytest.mark.asyncio
async def test_process_empty_messages(manager, memory_extractor):
    result = await manager.process_messages([])

    assert result == []
    memory_extractor.extract.assert_not_awaited()


@pytest.mark.asyncio
async def test_process_no_extracted_memories(
    manager,
    memory_extractor,
    memory_service
):
    memory_extractor.extract.return_value = []

    result = await manager.process_messages(["Hello KAREN"])

    assert result == []
    memory_service.remember.assert_not_awaited()
