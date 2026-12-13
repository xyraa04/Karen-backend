
from app.ai.ollama_client import OllamaClient
from app.context.context_builder import ContextBuilder
from app.context.context_budget_manager import ContextBudgetManager
from app.context.prompt_builder import PromptBuilder
from app.context.token_counter import TokenCounter
from app.core.config import settings
from app.repository.conversation_repository import ConversationRepository
from app.repository.memory_repository import MemoryRepository
from app.db.models import Message
from app.services.memory_service import MemoryService
from app.services.memory_extractor import MemoryExtractor
from app.services.memory_manager import MemoryManager


class ChatService:

    def __init__(
        self,
        ollama_client: OllamaClient,
        conversation_repository: ConversationRepository,
        memory_repository: MemoryRepository
    ):
        self.ollama_client = ollama_client
        self.conversation_repository = conversation_repository

        self.token_counter = TokenCounter()

        self.context_builder = ContextBuilder(
            token_counter=self.token_counter,
            max_messages=settings.CONTEXT_MAX_MESSAGES
        )

        self.context_budget_manager = ContextBudgetManager(
            token_counter=self.token_counter,
            max_context_tokens=settings.OLLAMA_NUM_CTX,
            response_reserve=settings.CONTEXT_RESPONSE_RESERVE
        )

        self.prompt_builder = PromptBuilder()

        # Long-term memory components.
        self.memory_service = MemoryService(memory_repository)

        self.memory_extractor = MemoryExtractor(
            ollama_client=ollama_client
        )

        self.memory_manager = MemoryManager(
            memory_extractor=self.memory_extractor,
            memory_service=self.memory_service
        )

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

        # 1. Save incoming user message.
        await self.conversation_repository.save_message(
            conversation_id,
            "user",
            message
        )

        # 2. Retrieve conversation history.
        history = await self.conversation_repository.get_messages(
            conversation_id
        )

        # 3. Retrieve long-term memories.
        memories = await self.memory_service.get_memories()

        print(
            f"KAREN: Retrieved {len(memories)} long-term memories."
        )

        memory_contents = [
            memory.content for memory in memories
        ]

        # 4. Build system prompt with long-term memories.
        initial_prompt = self.prompt_builder.build_prompt(
            context=[],
            memories=memory_contents
        )

        system_prompt = initial_prompt[0]["content"]

        # 5. Calculate remaining conversation budget.
        context_budget = (
            self.context_budget_manager.calculate_context_budget(
                system_prompt
            )
        )

        # 6. Select conversation history.
        context = self.context_builder.build_context(
            messages=history,
            token_budget=context_budget
        )

        # 7. Construct final prompt.
        prompt = self.prompt_builder.build_prompt(
            context=context,
            memories=memory_contents
        )

        # 8. Generate response.
        reply = await self.ollama_client.generate_response(prompt)

        # 9. Save assistant response.
        assistant_message = await self.conversation_repository.save_message(
            conversation_id,
            "assistant",
            reply
        )

        # 10. Extract and save new memories.
        try:
            saved_memories = (
                await self.memory_manager.process_messages([message])
            )

            print(
                f"KAREN: Saved {len(saved_memories)} new memories."
            )

        except Exception as error:
            print(f"KAREN memory extraction error: {error}")

        return assistant_message
