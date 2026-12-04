import json

from app.ai.ollama_client import OllamaClient
MEMORY_EXTRACTION_PROMPT = """
You are KAREN's long-term memory extraction system.

Your task is to identify useful, stable facts explicitly stated
by the user in the supplied conversation messages.

EXTRACTION RULES:
1. Extract only facts explicitly stated by the user.
2. Prefer stable personal details, preferences, projects and goals.
3. Ignore greetings, jokes, temporary questions and one-time requests.
4. Never extract sensitive personal information.
5. Never treat assistant messages as facts about the user.
6. Do not invent, infer or modify facts.
7. Avoid extracting duplicate information.
8. If no useful facts exist, return an empty memories array.

ALLOWED CATEGORIES:
- personal
- preferences
- projects
- goals
- general

OUTPUT:
Return valid JSON only, using this exact structure:

{
    "memories": [
        {
            "content": "A concise factual statement",
            "category": "personal"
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
        "general"
    }

    def __init__(self, ollama_client: OllamaClient):
        self.ollama_client = ollama_client

    async def extract(self, user_messages: list[str]) -> list[dict[str, str]]:

        if not user_messages:
            return []

        messages = [
            {
                "role": "system",
                "content": MEMORY_EXTRACTION_PROMPT
            },
            {
                "role": "user",
                "content": json.dumps({
                    "user_messages": user_messages
                })
            }
        ]

        response = await self.ollama_client.generate_response(messages)

        try:
            data = json.loads(response)
        except json.JSONDecodeError:
            return []

        if not isinstance(data, dict):
            return []

        memories = data.get("memories", [])

        if not isinstance(memories, list):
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

            if not content or category not in self.ALLOWED_CATEGORIES:
                continue

            validated_memories.append({
                "content": content,
                "category": category
            })

        return validated_memories
