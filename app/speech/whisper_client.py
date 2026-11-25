
from pathlib import Path

from faster_whisper import WhisperModel


class WhisperClient:
    """
    Handles local speech recognition using faster-whisper.
    """

    def __init__(
        self,
        model_size: str = "base",
        device: str = "cpu",
        compute_type: str = "int8"
    ):
        self.model = WhisperModel(
            model_size,
            device=device,
            compute_type=compute_type
        )

    def transcribe(
        self,
        audio_path: str | Path,
        language: str | None = None
    ) -> dict:

        audio_path = Path(audio_path)

        if not audio_path.exists():
            raise FileNotFoundError(
                f"Audio file not found: {audio_path}"
            )

        segments, info = self.model.transcribe(
            str(audio_path),
            language=language,
            beam_size=5,
            vad_filter=True
        )

        # Segments are generated lazily, so consume them here.
        transcription = " ".join(
            segment.text.strip()
            for segment in segments
        ).strip()

        return {
            "text": transcription,
            "language": info.language,
            "language_probability": info.language_probability,
            "duration": info.duration
        }
