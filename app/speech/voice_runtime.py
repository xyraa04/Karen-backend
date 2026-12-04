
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

    Supports barge-in: saying "Hey KAREN" while KAREN
    speaks will stop playback and start a new command.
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
        """Save captured microphone frames as a temporary WAV file."""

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
        """Capture speech until silence or maximum duration."""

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

    async def _speak_with_barge_in(self, text: str) -> bool:
        """
        Speak in a background thread while monitoring
        the microphone for the wake phrase.

        Returns True if interrupted.
        """

        if self.tts_client is None:
            return False

        # Start speech in a separate thread.
        playback_task = asyncio.create_task(
        asyncio.to_thread(
            self.tts_client.speak,
            text,
        )
        )

        interrupted = False

        try:
        # Keep listening until speech finishes.
            while not playback_task.done():

                try:
                    audio_frame = await asyncio.to_thread(
                    self.microphone.read,
                    0.1,
                    )

                except TimeoutError:
                    continue

                detected = await asyncio.to_thread(
                    self.wake_word_detector.process_frame,
                    audio_frame,
                )

                if detected:
                    print(
                        "\nKAREN: Wake phrase detected. "
                        "Interrupting speech..."
                        )

                    self.tts_client.stop()
                    interrupted = True
                    break

            # Wait for the playback thread to finish.
            await playback_task

        finally:
            if interrupted:
                self.tts_client.stop()

            self.microphone.clear_queue()
            self.wake_word_detector.reset()

        return interrupted

    async def _handle_command(self):
        """Capture, transcribe and process voice commands."""

        while True:
            frames = await asyncio.to_thread(
                self._capture_command
            )

            if not frames:
                await self._speak_with_barge_in(
                    "What's up with you? I'm still here."
                )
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
                    await self._speak_with_barge_in(
                        "I didn't quite catch that. Try again."
                    )
                    continue

                # Display transcription, but never speak it.
                print(f"\nYou: {message}")

                command = message.lower().strip(" .,!?")

                # Handle sleep locally.
                if command in {
                    "sleep",
                    "go to sleep",
                    "karen sleep",
                    "karen go to sleep",
                }:
                    await self._speak_with_barge_in(
                        "Going to sleep. Call me whenever you need me."
                    )
                    return

                # Generate the AI response.
                response = await self.chat_service.generate_response(
                    conversation_id=self.conversation_id,
                    message=message,
                )

                reply = response.content

                print(f"\nKAREN: {reply}\n")

                if not reply.strip():
                    continue

                # Speak the response and monitor for interruption.
                interrupted = await self._speak_with_barge_in(reply)

                if interrupted:
                    print("KAREN: Ready for your next question.")

                    # Acknowledge the interruption.
                    await self._speak_with_barge_in(
                        "Yes boss. I'm listening."
                    )

                    # Loop back to capture the next command.
                    continue

                # Response finished normally.
                return

            finally:
                if audio_path is not None:
                    audio_path.unlink(missing_ok=True)

    async def run(self):
        """Start KAREN's continuous voice interaction loop."""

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
                            self.microphone.clear_queue()
                            self.wake_word_detector.reset()

                            await self._speak_with_barge_in(
                                "Yes boss. I'm listening."
                            )

                            await self._handle_command()

                        except Exception as exc:
                            print(f"KAREN error: {exc}")

                        finally:
                            self.microphone.clear_queue()
                            self.wake_word_detector.reset()

                        print('Waiting for "Hey KAREN"...')

        except KeyboardInterrupt:
            if self.tts_client is not None:
                self.tts_client.stop()

            print("\nKAREN voice mode stopped.")
