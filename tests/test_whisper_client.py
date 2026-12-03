from types import SimpleNamespace

import pytest

from app.speech.whisper_client import WhisperClient


def test_whisper_transcription(tmp_path, monkeypatch):
    class FakeWhisperModel:
        def __init__(self, model_size, device, compute_type):
            pass

        def transcribe(self, audio_path, **kwargs):
            segments = [
                SimpleNamespace(text=" Hello"),
                SimpleNamespace(text=" KAREN"),
            ]

            info = SimpleNamespace(
                language="en",
                language_probability=0.99,
                duration=2.5,
            )

            return iter(segments), info

    monkeypatch.setattr(
        "app.speech.whisper_client.WhisperModel",
        FakeWhisperModel,
    )

    audio_file = tmp_path / "sample.wav"
    audio_file.write_bytes(b"fake audio")

    client = WhisperClient(model_size="base")
    result = client.transcribe(audio_file)

    assert result["text"] == "Hello KAREN"
    assert result["language"] == "en"
    assert result["language_probability"] == 0.99
    assert result["duration"] == 2.5


def test_whisper_rejects_missing_audio_file():
    client = WhisperClient.__new__(WhisperClient)

    with pytest.raises(FileNotFoundError):
        client.transcribe("missing.wav")