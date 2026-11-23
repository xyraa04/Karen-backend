
import pytest

from app.ai.ollama_client import OllamaClient


@pytest.mark.asyncio
async def test_ollama_client_generates_response():

    ollama_client = OllamaClient()

    try:
        messages = [
            {
                "role": "user",
                "content": "Introduce yourself as KAREN in two sentences."
            }
        ]
        conn_sts = await ollama_client.check_connection();
        assert conn_sts is True
        response = await ollama_client.generate_response(messages)

        print("\nKAREN RESPONSE:")
        print(response)

        assert isinstance(response, str)
        assert len(response.strip()) > 0

    finally:
        await ollama_client.close()