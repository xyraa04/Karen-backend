
import json
import re

from app.ai.ollama_client import OllamaClient


MEMORY_EXTRACTION_PROMPT = """
You are KAREN's long-term memory extraction system.

Extract useful, stable facts explicitly stated by the user.

RULES:
1. Extract explicit personal facts, preferences, projects and goals.
2. Extract information even when the user phrases it casually.
3. Never extract temporary questions or one-time requests.
4. Never invent or infer facts.
5. Never treat assistant responses as user facts.
6. Avoid duplicate facts.
7. Never extract sensitive personal information.
8. If there are no useful facts, return an empty memories array.

ALLOWED CATEGORIES:
- personal
- preferences
- projects
- goals
- general

Return valid JSON only, using this exact structure:

{
    "memories": [
        {
            "content": "The user prefers chicken biryani, Chinese and continental food.",
            "category": "preferences"
        }
    ]
}
"""


class MemoryExtractor:

    ALLOWED_CATEGORIES = {
        "personal",
        "preferences",
        "projects",
        "goals",
        "general",
    }

    def __init__(self, ollama_client: OllamaClient):
        self.ollama_client = ollama_client

    def _parse_json(self, response: str) -> dict:
        """Parse JSON even if Ollama wraps it in Markdown."""

        response = response.strip()

        # Remove Markdown code fences.
        response = re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            response,
            flags=re.IGNORECASE,
        ).strip()

        try:
            return json.loads(response)

        except json.JSONDecodeError:
            # Find the first JSON object in the response.
            start = response.find("{")

            if start == -1:
                raise ValueError("No JSON object found in Ollama response.")

            data, _ = json.JSONDecoder().raw_decode(
                response[start:]
            )

            return data

    async def extract(
        self,
        user_messages: list[str],
    ) -> list[dict[str, str]]:

        if not user_messages:
            return []

        messages = [
            {
                "role": "system",
                "content": MEMORY_EXTRACTION_PROMPT,
            },
            {
                "role": "user",
                "content": json.dumps({
                    "user_messages": user_messages
                }),
            },
        ]

        response = await self.ollama_client.generate_response(messages)

        try:
            data = self._parse_json(response)

        except (ValueError, json.JSONDecodeError) as error:
            print(f"KAREN memory extraction parsing failed: {error}")
            print(f"KAREN memory extraction response: {response!r}")
            return []

        if not isinstance(data, dict):
            print("KAREN memory extraction returned an invalid structure.")
            return []

        memories = data.get("memories", [])

        if not isinstance(memories, list):
            print("KAREN memory extraction: 'memories' must be a list.")
            return []

        validated_memories = []

        for memory in memories:

            if not isinstance(memory, dict):
                continue

            content = memory.get("content")
            category = memory.get("category")

            if not isinstance(content, str):
                continue

            if not isinstance(category, str):
                continue

            content = content.strip()
            category = category.strip().lower()

            if not content:
                continue

            if category not in self.ALLOWED_CATEGORIES:
                continue

            validated_memories.append({
                "content": content,
                "category": category,
            })

        print(
            f"KAREN memory extractor: "
            f"{len(validated_memories)} memories extracted."
        )

        return validated_memories
