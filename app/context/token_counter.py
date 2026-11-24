
import math


class TokenCounter:
    """
    Estimates token usage for text.

    This is a lightweight approximation, not an
    exact model-specific tokenizer.
    """

    def __init__(self, chars_per_token: float = 4.0):
        if chars_per_token <= 0:
            raise ValueError("chars_per_token must be greater than zero")

        self.chars_per_token = chars_per_token

    def count_tokens(self, text: str) -> int:
        """
        Estimate the number of tokens in a text string.
        """

        if not text:
            return 0

        return math.ceil(len(text) / self.chars_per_token)

    def count_message_tokens(self, message: dict[str, str]) -> int:
        """
        Estimate tokens in a chat message, including
        a small allowance for message formatting.
        """

        role = message.get("role", "")
        content = message.get("content", "")

        text = f"{role}: {content}"

        # Approximate overhead for chat-message formatting.
        formatting_overhead = 4

        return self.count_tokens(text) + formatting_overhead

    def count_messages_tokens(
        self,
        messages: list[dict[str, str]]
    ) -> int:
        """
        Estimate total tokens across multiple messages.
        """

        return sum(
            self.count_message_tokens(message)
            for message in messages
        )
