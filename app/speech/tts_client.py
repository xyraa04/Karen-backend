
import io
import wave
import threading
from pathlib import Path
from typing import Optional

import numpy as np
import sounddevice as sd
from piper import PiperVoice


class TTSClient:
    """
    Local text-to-speech client using Piper.

    Loads the voice model once and reuses it for every response.
    """

    def __init__(
        self,
        model_path: Optional[str | Path] = None,
        device: Optional[int] = None,
    ):
        self.model_path = (
            Path(model_path)
            if model_path is not None
            else Path(__file__).resolve().parent
            / "models"
            / "piper"
            / "en_US-amy-medium.onnx"
        )

        self.device = device

        self.output_stream = None
        self.playback_lock = threading.Lock()
        self.stop_event = threading.Event()

        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Piper voice model not found: {self.model_path}"
            )

        print("KAREN: Loading voice model...")

        self.voice = PiperVoice.load(str(self.model_path))

        print("KAREN: Voice model loaded successfully.")

    def synthesize(self, text: str) -> tuple[np.ndarray, int]:
        """Convert text into audio samples."""

        if not isinstance(text, str):
            raise TypeError("Text must be a string.")

        text = text.strip()

        if not text:
            raise ValueError("Cannot synthesize empty text.")

        audio_buffer = io.BytesIO()

        with wave.open(audio_buffer, "wb") as wav_file:
            self.voice.synthesize_wav(text, wav_file)

        audio_buffer.seek(0)

        with wave.open(audio_buffer, "rb") as wav_file:
            sample_rate = wav_file.getframerate()
            channels = wav_file.getnchannels()
            sample_width = wav_file.getsampwidth()

            if sample_width != 2:
                raise ValueError(
                    f"Unsupported audio sample width: {sample_width}"
                )

            audio_bytes = wav_file.readframes(
                wav_file.getnframes()
            )

        audio = np.frombuffer(audio_bytes, dtype=np.int16)

        if channels > 1:
            audio = audio.reshape(-1, channels)

        return audio, sample_rate

    def speak(self, text: str):
        """Generate and play speech using an interruptible output stream."""

        audio, sample_rate = self.synthesize(text)

        if audio.size == 0:
            return

        print(
            f"KAREN audio: sample_rate={sample_rate}, "
            f"shape={audio.shape}, dtype={audio.dtype}"
        )

        if audio.ndim == 1:
            audio = audio.reshape(-1, 1)

        self.stop_event.clear()

        stream = None

        try:
            stream = sd.OutputStream(
                samplerate=sample_rate,
                channels=audio.shape[1],
                dtype="int16",
                device=self.device,
                latency="high",
            )

            with self.playback_lock:
                self.output_stream = stream

            with stream:
                chunk_size = 2048

                for start in range(0, len(audio), chunk_size):
                    if self.stop_event.is_set():
                        break

                    chunk = audio[start:start + chunk_size]
                    stream.write(chunk)

        except Exception as exc:
            if not self.stop_event.is_set():
                print(f"KAREN playback error: {exc}")

        finally:
            with self.playback_lock:
                if self.output_stream is stream:
                    self.output_stream = None

    def stop(self) -> None:
        """Interrupt active playback."""

        self.stop_event.set()

        with self.playback_lock:
            stream = self.output_stream

        if stream is not None:
            try:
                stream.abort()
            except Exception as exc:
                print(f"KAREN playback stop warning: {exc}")

    def is_speaking(self) -> bool:
        with self.playback_lock:
            stream = self.output_stream

            return (
                stream is not None
                and stream.active
            )
