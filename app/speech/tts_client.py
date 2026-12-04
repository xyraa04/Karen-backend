
import io
import wave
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

        # Generate WAV audio in memory.
        with wave.open(audio_buffer, "wb") as wav_file:
            self.voice.synthesize_wav(text, wav_file)

        audio_buffer.seek(0)

        # Extract audio samples and sample rate.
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
        """Generate and play speech, blocking the calling thread."""

        audio, sample_rate = self.synthesize(text)

        if audio.size == 0:
            return

        sd.play(
            audio,
            samplerate=sample_rate,
            device=self.device,
            blocking=True,
        )   

   
    def stop(self) -> None:
        """Stop current audio playback."""

        sd.stop()

    def is_speaking(self) -> bool:
        return sd.get_stream().active if sd.get_stream() else False
