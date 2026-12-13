
import asyncio
import tempfile
from pathlib import Path
from typing import Callable

import numpy as np
import soundfile as sf


class VoiceRuntime:

    def __init__(
        self,
        microphone,
        wake_word_detector,
        whisper_client,
        chat_service,
        conversation_id,
        audio_processor,
        silence_duration=1.2,
        speech_timeout=5.0,
        max_command_duration=15.0,
        tts_client=None,
        state_callback: Callable[[str], None] | None = None,
    ):
        self.microphone = microphone
        self.wake_word_detector = wake_word_detector
        self.whisper_client = whisper_client
        self.chat_service = chat_service
        self.conversation_id = conversation_id
        self.audio_processor = audio_processor

        self.silence_duration = silence_duration
        self.speech_timeout = speech_timeout
        self.max_command_duration = max_command_duration

        self.tts_client = tts_client
        self.state_callback = state_callback

        self.is_running = True

    def _set_state(self, state: str):
        if self.state_callback is not None:
            self.state_callback(state)

    async def _capture_command(self):
        self._set_state("listening")
        print("Listening for command...")

        frames = []
        silence_start = None
        speech_started = False

        start_time = asyncio.get_running_loop().time()

        while True:
            try:
                audio = await asyncio.to_thread(
                    self.microphone.read,
                    timeout=0.5
                )
            except TimeoutError:
                continue

            if audio is None:
                continue

            audio = np.asarray(audio).flatten()
            frames.append(audio)

            volume = self.audio_processor.rms(audio)
            current_time = asyncio.get_running_loop().time()

            if volume > 0.01:
                speech_started = True
                silence_start = None

            elif speech_started:
                if silence_start is None:
                    silence_start = current_time

                if current_time - silence_start >= self.silence_duration:
                    break

            if (
                not speech_started
                and current_time - start_time >= self.speech_timeout
            ):
                break

            if current_time - start_time >= self.max_command_duration:
                break

        if not frames or not speech_started:
            return None

        audio_data = np.concatenate(frames)

        self._set_state("thinking")

        return self.audio_processor.process(
            audio_data,
            original_sample_rate=self.microphone.sample_rate,
        )

    async def _speak_with_barge_in(self, text):
        """
        Play speech while continuously monitoring the microphone.

        Returns True if the wake word interrupts playback.
        """

        if self.tts_client is None:
            return False

        self._set_state("speaking")

        print("KAREN is speaking. Listening for interruption...")

        playback_task = asyncio.create_task(
            asyncio.to_thread(
                self.tts_client.speak,
                text
            )
        )

        try:
            while not playback_task.done():

                try:
                    audio = await asyncio.to_thread(
                        self.microphone.read,
                        timeout=0.1
                    )

                except TimeoutError:
                    continue

                if audio is None:
                    continue

                detected = self.wake_word_detector.process_frame(audio)

                if detected:
                    print("BARGE-IN DETECTED! Stopping KAREN.")

                    # Stop Piper immediately.
                    await asyncio.to_thread(
                        self.tts_client.stop
                    )

                    await playback_task

                    return True

            # Playback completed normally.
            await playback_task

            return False

        except Exception:
            if not playback_task.done():
                await asyncio.to_thread(self.tts_client.stop)

                try:
                    await playback_task
                except Exception:
                    pass

            raise

    async def _handle_command(self):

        # Loop allows repeated interruptions without recursive calls.
        while self.is_running:

            audio = await self._capture_command()

            if audio is None:
                if self.tts_client:
                    interrupted = await self._speak_with_barge_in(
                        "What's up with you?"
                    )

                    if interrupted:
                        continue

                self._set_state("sleeping")
                return

            self._set_state("thinking")

            audio_path = None

            try:
                with tempfile.NamedTemporaryFile(
                    suffix=".wav",
                    delete=False
                ) as temp_audio:
                    audio_path = Path(temp_audio.name)

                sf.write(
                    str(audio_path),
                    audio,
                    self.audio_processor.target_sample_rate,
                    subtype="PCM_16",
                )

                transcription_result = await asyncio.to_thread(
                    self.whisper_client.transcribe,
                    audio_path,
                )

                transcription = transcription_result["text"]

            finally:
                if audio_path is not None:
                    audio_path.unlink(missing_ok=True)

            if not transcription or not transcription.strip():
                self._set_state("sleeping")
                return

            command = transcription.strip()

            print(f"You: {command}")

            if command.lower() == "sleep karen":

                if self.tts_client:
                    interrupted = await self._speak_with_barge_in(
                        "Going to sleep."
                    )

                    if interrupted:
                        continue

                self._set_state("sleeping")
                return

            self._set_state("thinking")

            assistant_message = await self.chat_service.generate_response(
                conversation_id=self.conversation_id,
                message=command,
            )

            response = assistant_message.content

            print(f"KAREN: {response}")

            if self.tts_client:
                interrupted = await self._speak_with_barge_in(response)

                if interrupted:
                    # Capture the new command immediately.
                    continue

            self._set_state("sleeping")
            return

    async def run(self):

        self._set_state("sleeping")

        print("KAREN is running. Say 'Hey KAREN'.")

        try:
            await asyncio.to_thread(self.microphone.start)

            while self.is_running:

                try:
                    audio = await asyncio.to_thread(
                        self.microphone.read,
                        timeout=0.5
                    )

                except TimeoutError:
                    continue

                detected = self.wake_word_detector.process_frame(audio)

                if detected:
                    print("Wake word detected!")

                    interrupted = False

                    if self.tts_client:
                        interrupted = await self._speak_with_barge_in(
                            "Yes boss, I'm listening."
                        )

                    # Clear old audio only after normal greeting playback.
                    # Never clear after barge-in: it may contain your command.
                    if not interrupted:
                        self.microphone.clear_queue()

                    await self._handle_command()

        except asyncio.CancelledError:
            self.is_running = False
            raise

        finally:
            self._set_state("sleeping")

            if self.tts_client:
                await asyncio.to_thread(self.tts_client.stop)

            await asyncio.to_thread(self.microphone.stop)

            print("KAREN voice runtime stopped.")
