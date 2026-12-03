
import json

import numpy as np
import pytest

from app.speech.wake_word_detector import WakeWordDetector


class FakeRecognizer:
    """Mock Vosk recognizer for unit testing."""

    def __init__(self, result):
        self.result = result
        self.reset_called = False
        self.received_audio = None

    def AcceptWaveform(self, audio_bytes):
        self.received_audio = audio_bytes
        return True

    def Result(self):
        return json.dumps({"text": self.result})

    def Reset(self):
        self.reset_called = True


def create_detector(recognized_text):
    """Create a detector without loading the actual Vosk model."""

    detector = WakeWordDetector.__new__(WakeWordDetector)

    detector.wake_word = "hey karen"
    detector.recognizer = FakeRecognizer(recognized_text)

    return detector


def test_detects_wake_phrase():
    detector = create_detector("hey karen")

    audio_frame = np.zeros(400, dtype=np.int16)

    result = detector.process_frame(audio_frame)

    assert result is True
    assert detector.recognizer.reset_called is True


def test_ignores_unrelated_speech():
    detector = create_detector("hello there")

    audio_frame = np.zeros(400, dtype=np.int16)

    result = detector.process_frame(audio_frame)

    assert result is False
    assert detector.recognizer.reset_called is False


def test_accepts_raw_audio_bytes():
    detector = create_detector("hello")

    result = detector.process_frame(b"audio data")

    assert result is False
    assert detector.recognizer.received_audio == b"audio data"


def test_empty_audio_returns_false():
    detector = create_detector("")

    result = detector.process_frame(b"")

    assert result is False
    assert detector.recognizer.received_audio is None


def test_rejects_wrong_numpy_dtype():
    detector = create_detector("hey karen")

    audio_frame = np.zeros(400, dtype=np.float32)

    with pytest.raises(ValueError):
        detector.process_frame(audio_frame)


def test_rejects_invalid_input_type():
    detector = create_detector("hey karen")

    with pytest.raises(TypeError):
        detector.process_frame("invalid audio")
