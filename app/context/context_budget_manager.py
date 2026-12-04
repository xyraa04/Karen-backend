
from app.context.token_counter import TokenCounter


class ContextBudgetManager:
    """
    Calculates the available token budget for conversation context.
    """

    def __init__(
        self,
        token_counter: TokenCounter,
        max_context_tokens: int = 8192,
        response_reserve: int = 1024,
        formatting_overhead: int = 100
    ):
        if max_context_tokens <= 0:
            raise ValueError("max_context_tokens must be greater than zero")

        if response_reserve < 0:
            raise ValueError("response_reserve cannot be negative")

        if formatting_overhead < 0:
            raise ValueError("formatting_overhead cannot be negative")

        self.token_counter = token_counter
        self.max_context_tokens = max_context_tokens
        self.response_reserve = response_reserve
        self.formatting_overhead = formatting_overhead

    def calculate_context_budget(self, system_prompt: str) -> int:
        """
        Calculate available tokens for conversation history.

        Formula:
        Total context window
        - Actual system prompt tokens
        - Response reserve
        - Formatting overhead
        """

        system_tokens = self.token_counter.count_tokens(system_prompt)

        available_tokens = (
            self.max_context_tokens
            - system_tokens
            - self.response_reserve
            - self.formatting_overhead
        )

        if available_tokens <= 0:
            raise ValueError(
                "Insufficient context budget. "
                "Reduce the system prompt or reserved tokens, "
                "or increase the model context window."
            )

        return available_tokens
