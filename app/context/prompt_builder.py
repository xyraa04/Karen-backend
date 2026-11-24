from app.core.prompts import KAREN_SYSTEM_PROMPT


class PromptBuilder:

    def build_prompt(
        self,
        context: list[dict[str, str]]
    ) -> list[dict[str, str]]:

        messages = [
            {
                "role": "system",
                "content": KAREN_SYSTEM_PROMPT
            },
            *context
        ]

        return messages