
from app.core.prompts import KAREN_SYSTEM_PROMPT


class PromptBuilder:

    def build_prompt(
        self,
        context: list[dict[str, str]],
        memories: list[str] | None = None
    ) -> list[dict[str, str]]:

        system_prompt = KAREN_SYSTEM_PROMPT

        if memories:
            memory_context = "\n".join(
                f"- {memory}" for memory in memories
            )

            system_prompt += f"""

LONG-TERM MEMORY:
The following are previously stored facts about the user.
Use them when relevant to the current conversation.
Do not assume information beyond these facts.

{memory_context}
"""

        messages = [
            {
                "role": "system",
                "content": system_prompt
            },
            *context
        ]

        return messages
