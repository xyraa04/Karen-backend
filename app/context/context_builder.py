
from app.db.models import Message
from app.context.token_counter import TokenCounter


class ContextBuilder:
    """
    Selects recent conversation messages within a token budget.
    """

    def __init__(
        self,
        token_counter: TokenCounter,
        max_messages: int = 20
    ):
        if max_messages <= 0:
            raise ValueError("max_messages must be greater than zero")

        self.token_counter = token_counter
        self.max_messages = max_messages

    def build_context(
        self,
        messages: list[Message],
        token_budget: int
    ) -> list[dict[str, str]]:
        """
        Select the newest consecutive messages that fit
        within the supplied token budget.

        Input messages must be in chronological order.
        """

        if token_budget <= 0:
            raise ValueError("token_budget must be greater than zero")

        recent_messages = messages[-self.max_messages:]

        selected_messages = []
        total_tokens = 0

        # Start with the newest message and work backwards.
        for message in reversed(recent_messages):

            if message.role not in ("user", "assistant"):
                raise ValueError(
                    f"Unsupported message role: {message.role}"
                )

            formatted_message = {
                "role": message.role,
                "content": message.content
            }

            message_tokens = self.token_counter.count_message_tokens(
                formatted_message
            )

            # Never silently discard the newest message.
            if not selected_messages and message_tokens > token_budget:
                raise ValueError(
                    "The latest message exceeds the context token budget"
                )

            # Stop when the next older message doesn't fit.
            if total_tokens + message_tokens > token_budget:
                break

            selected_messages.append(formatted_message)
            total_tokens += message_tokens

        # Restore chronological order.
        selected_messages.reverse()

        return selected_messages
