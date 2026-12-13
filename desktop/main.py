
import sys
import asyncio

from PySide6.QtWidgets import QApplication
from qasync import QEventLoop

from desktop.window import KarenWindow

from app.ai.ollama_client import OllamaClient
from app.db.database import AsyncSessionLocal, init_db, close_db
from app.repository.conversation_repository import ConversationRepository
from app.repository.memory_repository import MemoryRepository
from app.services.chat_service import ChatService
from app.services.conversation_service import ConversationService

from app.speech.micro_phone import Microphone
from app.speech.wake_word_detector import WakeWordDetector
from app.speech.whisper_client import WhisperClient
from app.speech.audio_processor import AudioProcessor
from app.speech.tts_client import TTSClient
from app.speech.voice_runtime import VoiceRuntime


async def start_karen(window):
    ollama_client = OllamaClient()

    try:
        await init_db()

        await ollama_client.check_connection()
        print("Ollama connection established.")

        async with AsyncSessionLocal() as session:
            repository = ConversationRepository(session)
            memory_repository = MemoryRepository(session)

            conversation_service = ConversationService(repository)

            conversation = await conversation_service.create_conversation(
                title="KAREN Desktop Conversation"
            )

            conversation_id = str(conversation.id)
            print(f"Conversation ID: {conversation_id}")

            chat_service = ChatService(
                ollama_client=ollama_client,
                conversation_repository=repository,
                memory_repository=memory_repository,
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

            tts_client = TTSClient()

            runtime = VoiceRuntime(
                microphone=microphone,
                wake_word_detector=wake_word_detector,
                whisper_client=whisper_client,
                chat_service=chat_service,
                conversation_id=conversation_id,
                audio_processor=audio_processor,
                tts_client=tts_client,
                state_callback=window.state_changed.emit,
            )

            await runtime.run()

    except asyncio.CancelledError:
        print("KAREN shutdown requested.")
        raise

    except Exception as exc:
        print(f"KAREN startup/runtime error: {exc}")
        window.state_changed.emit("sleeping")

    finally:
        await ollama_client.close()
        await close_db()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("KAREN")

    loop = QEventLoop(app)
    asyncio.set_event_loop(loop)

    window = KarenWindow()
    window.show()

    runtime_task = loop.create_task(start_karen(window))

    async def shutdown():
        runtime_task.cancel()

        try:
            await runtime_task
        except asyncio.CancelledError:
            pass

        window.allow_close = True
        window.close()
        app.quit()

    def request_shutdown():
        loop.create_task(shutdown())

    window.shutdown_requested.connect(request_shutdown)

    with loop:
        loop.run_forever()


if __name__ == "__main__":
    main()
