
import json
from pathlib import Path

import numpy as np
from vosk import KaldiRecognizer, Model


class WakeWordDetector:
    """
    Detects the configured wake phrase from incoming audio frames.

    Does not open or manage a microphone.
    Receives 16 kHz, mono, int16 audio from Microphone.
    """

    SAMPLE_RATE = 16000

    def __init__(
        self,
        model_path: str | Path | None = None,
        wake_word: str = "hey karen",
    ):
        self.model_path = Path(
            model_path
            or Path(__file__).parent
            / "models"
            / "vosk-model-small-en-us-0.15"
        )

        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Vosk model not found: {self.model_path}"
            )

        self.wake_word = wake_word.lower().strip()

        self.model = Model(str(self.model_path))

        grammar = json.dumps([
            self.wake_word,
            "[unk]",
        ])

        self.recognizer = KaldiRecognizer(
            self.model,
            self.SAMPLE_RATE,
            grammar,
        )

        print(f"Wake-word detector ready: {self.wake_word}")

    def process_frame(self, audio_frame: np.ndarray | bytes) -> bool:
        """
        Process one microphone frame.

        Args:
            audio_frame: Mono int16 audio, or its raw bytes.

        Returns:
            True if the wake phrase was detected, otherwise False.
        """

        if isinstance(audio_frame, np.ndarray):
            if audio_frame.dtype != np.int16:
                raise ValueError("Audio frame must use int16 format.")

            audio_bytes = np.ascontiguousarray(
                audio_frame
            ).tobytes()

        elif isinstance(audio_frame, bytes):
            audio_bytes = audio_frame

        else:
            raise TypeError(
                "Audio frame must be a NumPy array or bytes."
            )

        if not audio_bytes:
            return False

        if self.recognizer.AcceptWaveform(audio_bytes):
            result = json.loads(self.recognizer.Result())
            recognized_text = result.get("text", "").lower().strip()

            if self.wake_word in recognized_text:
                print("Hey KAREN detected!")
                self.reset()
                return True

        return False

    def reset(self) -> None:
        """Reset recognition state after activation."""

        self.recognizer.Reset()
