
import json
import pytest

from unittest.mock import AsyncMock

from app.services.memory_extractor import MemoryExtractor


@pytest.fixture
def ollama_client():
    client = AsyncMock()
    return client


@pytest.fixture
def extractor(ollama_client):
    return MemoryExtractor(ollama_client)


@pytest.mark.asyncio
async def test_extract_valid_memories(extractor, ollama_client):
    ollama_client.generate_response.return_value = json.dumps({
        "memories": [
            {
                "content": "The user is building KAREN.",
                "category": "projects"
            }
        ]
    })

    result = await extractor.extract(["I am building KAREN."])

    assert len(result) == 1
    assert result[0]["content"] == "The user is building KAREN."
    assert result[0]["category"] == "projects"


@pytest.mark.asyncio
async def test_extract_empty_input(extractor, ollama_client):
    result = await extractor.extract([])

    assert result == []
    ollama_client.generate_response.assert_not_called()


@pytest.mark.asyncio
async def test_extract_invalid_json(extractor, ollama_client):
    ollama_client.generate_response.return_value = "invalid json"

    result = await extractor.extract(["I am building KAREN."])

    assert result == []


@pytest.mark.asyncio
async def test_extract_rejects_invalid_category(extractor, ollama_client):
    ollama_client.generate_response.return_value = json.dumps({
        "memories": [
            {
                "content": "Some fact",
                "category": "unknown"
            }
        ]
    })

    result = await extractor.extract(["Some user message"])

    assert result == []


@pytest.mark.asyncio
async def test_extract_skips_malformed_entries(extractor, ollama_client):
    ollama_client.generate_response.return_value = json.dumps({
        "memories": [
            "invalid entry",
            {
                "content": "Valid project",
                "category": "projects"
            },
            {
                "content": 123,
                "category": "personal"
            }
        ]
    })

    result = await extractor.extract(["I am building a project"])

    assert len(result) == 1
    assert result[0]["content"] == "Valid project"


@pytest.mark.asyncio
async def test_extract_missing_memories_field(extractor, ollama_client):
    ollama_client.generate_response.return_value = json.dumps({
        "other": "data"
    })

    result = await extractor.extract(["Some user message"])

    assert result == []
