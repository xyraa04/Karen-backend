
import asyncio
import tempfile
import time
import wave

from pathlib import Path

import numpy as np

from app.speech.micro_phone import Microphone
from app.speech.wake_word_detector import WakeWordDetector
from app.speech.whisper_client import WhisperClient
from app.speech.audio_processor import AudioProcessor
from app.speech.tts_client import TTSClient


class VoiceRuntime:
    """
    Coordinates KAREN's voice interaction.

    Microphone -> Wake word -> Command capture
    -> Whisper -> ChatService -> TTS -> Speaker
    """

    def __init__(
        self,
        microphone: Microphone,
        wake_word_detector: WakeWordDetector,
        whisper_client: WhisperClient,
        chat_service,
        conversation_id: str,
        audio_processor: AudioProcessor | None = None,
        silence_duration: float = 1.2,
        speech_timeout: float = 8.0,
        max_command_duration: float = 15.0,
        tts_client: TTSClient | None = None,
    ):
        self.microphone = microphone
        self.wake_word_detector = wake_word_detector
        self.whisper_client = whisper_client
        self.chat_service = chat_service
        self.conversation_id = conversation_id
        self.tts_client = tts_client

        self.audio_processor = audio_processor or AudioProcessor()

        self.silence_duration = silence_duration
        self.speech_timeout = speech_timeout
        self.max_command_duration = max_command_duration

        self.sample_rate = microphone.sample_rate

    def _save_audio(self, frames: list[np.ndarray]) -> Path:
        """Save microphone frames as a temporary WAV file."""

        audio = np.concatenate(
            [frame.reshape(-1) for frame in frames]
        ).astype(np.int16)

        with tempfile.NamedTemporaryFile(
            suffix=".wav",
            delete=False,
        ) as temp_file:
            audio_path = Path(temp_file.name)

        with wave.open(str(audio_path), "wb") as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(self.sample_rate)
            wav_file.writeframes(audio.tobytes())

        return audio_path

    def _capture_command(self) -> list[np.ndarray] | None:
        """Capture speech until silence or the maximum duration."""

        print("\nKAREN: I'm listening...")

        frames = []
        speech_started = False

        listening_started_at = time.monotonic()
        speech_started_at = None
        last_speech_time = None

        while True:
            current_time = time.monotonic()

            if not speech_started:
                if current_time - listening_started_at >= self.speech_timeout:
                    print("KAREN: I didn't hear anything.")
                    return None

            else:
                if current_time - speech_started_at >= self.max_command_duration:
                    break

                if (
                    last_speech_time is not None
                    and current_time - last_speech_time >= self.silence_duration
                ):
                    break

            try:
                audio_frame = self.microphone.read(timeout=0.5)

            except TimeoutError:
                continue

            current_time = time.monotonic()
            is_silent = self.audio_processor.is_silence(audio_frame)

            if not speech_started:
                if is_silent:
                    continue

                speech_started = True
                speech_started_at = current_time
                print("KAREN: Go ahead.")

            frames.append(audio_frame)

            if not is_silent:
                last_speech_time = current_time

        return frames or None

    async def _handle_command(self):
        """Transcribe a command and send it to ChatService."""

        frames = await asyncio.to_thread(self._capture_command)

        if not frames:
            return

        audio_path = None

        try:
            audio_path = self._save_audio(frames)

            print("KAREN: Processing your command...")

            transcription = await asyncio.to_thread(
                self.whisper_client.transcribe,
                audio_path,
                "en",
            )

            message = transcription["text"].strip()

            if not message:
                print("KAREN: I couldn't understand that.")
                return

            print(f"\nYou: {message}")

            response = await self.chat_service.generate_response(
                conversation_id=self.conversation_id,
                message=message,
            )

            reply = response.content

            print(f"\nKAREN: {reply}\n")

            # Speak the response if TTS is configured.
            if self.tts_client is not None and reply.strip():
                try:
                    await asyncio.to_thread(
                        self.tts_client.speak,
                        reply,
                    )

                except Exception as exc:
                    print(f"KAREN TTS error: {exc}")

        finally:
            if audio_path is not None:
                audio_path.unlink(missing_ok=True)

    async def run(self):
        """Start the continuous voice interaction loop."""

        print("\n================================")
        print("       KAREN VOICE MODE")
        print("================================")
        print('Say "Hey KAREN" to activate.')
        print("Press Ctrl+C to stop.\n")

        try:
            with self.microphone:
                while True:
                    audio_frame = await asyncio.to_thread(
                        self.microphone.read
                    )

                    detected = await asyncio.to_thread(
                        self.wake_word_detector.process_frame,
                        audio_frame,
                    )

                    if detected:
                        print("\nKAREN ACTIVATED")

                        try:
                            await self._handle_command()

                        except Exception as exc:
                            print(f"KAREN error: {exc}")

                        finally:
                            self.microphone.clear_queue()
                            self.wake_word_detector.reset()

                        print('Waiting for "Hey KAREN"...')

        except KeyboardInterrupt:
            print("\nKAREN voice mode stopped.")
