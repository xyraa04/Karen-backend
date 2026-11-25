
from app.speech.whisper_client import WhisperClient


def test_whisper_transcription():
    client = WhisperClient(model_size="base")

    result = client.transcribe(
        "tests/assets/sample.wav"
    )

    assert isinstance(result["text"], str)
    assert isinstance(result["language"], str)
    assert result["duration"] > 0

    print(result)
