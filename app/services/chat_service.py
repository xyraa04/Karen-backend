
from app.ai.ollama_client import OllamaClient
from app.context.context_builder import ContextBuilder
from app.context.context_budget_manager import ContextBudgetManager
from app.context.prompt_builder import PromptBuilder
from app.context.token_counter import TokenCounter
from app.core.config import settings
from app.core.prompts import KAREN_SYSTEM_PROMPT
from app.repository.conversation_repository import ConversationRepository
from app.db.models import Message


class ChatService:

    def __init__(
        self,
        ollama_client: OllamaClient,
        conversation_repository: ConversationRepository
    ):
        self.ollama_client = ollama_client
        self.conversation_repository = conversation_repository

        # Shared token counter.
        self.token_counter = TokenCounter()

        # Selects recent conversation messages.
        self.context_builder = ContextBuilder(
            token_counter=self.token_counter,
            max_messages=settings.CONTEXT_MAX_MESSAGES
        )

        # Calculates the available conversation budget.
        self.context_budget_manager = ContextBudgetManager(
            token_counter=self.token_counter,
            max_context_tokens=settings.OLLAMA_NUM_CTX,
            response_reserve=settings.CONTEXT_RESPONSE_RESERVE
        )

        # Constructs the final LLM prompt.
        self.prompt_builder = PromptBuilder()

    async def generate_response(
        self,
        conversation_id: str,
        message: str
    ) -> Message:

        conversation = await self.conversation_repository.get_conversation(
            conversation_id
        )

        if conversation is None:
            raise ValueError("Conversation not found")

        # 1. Save the incoming user message.
        await self.conversation_repository.save_message(
            conversation_id,
            "user",
            message
        )

        # 2. Retrieve conversation history.
        history = await self.conversation_repository.get_messages(
            conversation_id
        )

        # 3. Calculate the available conversation token budget.
        context_budget = (
            self.context_budget_manager.calculate_context_budget(
                KAREN_SYSTEM_PROMPT
            )
        )

        # 4. Select messages within the calculated budget.
        context = self.context_builder.build_context(
            messages=history,
            token_budget=context_budget
        )

        # 5. Construct the final LLM prompt.
        prompt = self.prompt_builder.build_prompt(context)

        # 6. Generate the response.
        reply = await self.ollama_client.generate_response(prompt)

        # 7. Save the assistant response.
        assistant_message = await self.conversation_repository.save_message(
            conversation_id,
            "assistant",
            reply
        )

        return assistant_message
