
import asyncio
import argparse

from app.ai.ollama_client import OllamaClient
from app.db.database import AsyncSessionLocal, init_db, close_db
from app.repository.conversation_repository import ConversationRepository
from app.services.chat_service import ChatService
from app.services.conversation_service import ConversationService

from app.speech.micro_phone import Microphone
from app.speech.wake_word_detector import WakeWordDetector
from app.speech.whisper_client import WhisperClient
from app.speech.audio_processor import AudioProcessor
from app.speech.tts_client import TTSClient
from app.speech.voice_runtime import VoiceRuntime
from app.repository.memory_repository import MemoryRepository

async def main():
    parser = argparse.ArgumentParser(
        description="Start KAREN voice assistant"
    )

    parser.add_argument(
        "--conversation-id",
        default=None,
        help="Existing conversation ID to continue",
    )

    args = parser.parse_args()

    await init_db()

    ollama_client = OllamaClient()

    try:
        await ollama_client.check_connection()
        print("Ollama connection established.")

        async with AsyncSessionLocal() as session:
            repository = ConversationRepository(session)
            memory_repository = MemoryRepository(session)
            conversation_service = ConversationService(repository)


            conversation = None

            if args.conversation_id:
                conversation = await conversation_service.get_conversation(
                    args.conversation_id
                )

                if conversation is None:
                    raise ValueError(
                        f"Conversation not found: {args.conversation_id}"
                    )

            else:
                conversation = await conversation_service.create_conversation(
                    title="KAREN Voice Conversation"
                )

            conversation_id = str(conversation.id)

            print(f"Conversation ID: {conversation_id}")

            chat_service = ChatService(
                ollama_client=ollama_client,
                conversation_repository=repository,
                memory_repository=memory_repository
            )

            microphone = Microphone(
                sample_rate=16000,
                channels=1,
                block_size=4000,
            )

            wake_word_detector = WakeWordDetector()

            whisper_client = WhisperClient(
                model_size="base",
                device="cpu",
                compute_type="int8",
            )

            audio_processor = AudioProcessor(
                target_sample_rate=16000,
            )

            # Initialize KAREN's voice.
            tts_client = TTSClient()

            runtime = VoiceRuntime(
                microphone=microphone,
                wake_word_detector=wake_word_detector,
                whisper_client=whisper_client,
                chat_service=chat_service,
                conversation_id=conversation_id,
                audio_processor=audio_processor,
                tts_client=tts_client,
            )

            await runtime.run()

    finally:
        await ollama_client.close()
        await close_db()


if __name__ == "__main__":
    asyncio.run(main())
