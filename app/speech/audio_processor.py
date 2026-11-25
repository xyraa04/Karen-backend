
from math import gcd

import numpy as np
from scipy.signal import resample_poly


class AudioProcessor:
    """
    Prepares microphone audio for speech recognition.

    Responsibilities:
        - Convert stereo audio to mono.
        - Resample audio to the required sample rate.
        - Normalize audio when requested.
        - Convert audio to int16 for Vosk.
        - Measure audio volume and detect silence.
    """

    def __init__(
        self,
        target_sample_rate: int = 16000,
        silence_threshold: float = 0.01,
    ):
        self.target_sample_rate = target_sample_rate
        self.silence_threshold = silence_threshold

    @staticmethod
    def to_float32(audio: np.ndarray) -> np.ndarray:
        """Convert audio into the float32 range [-1, 1]."""

        audio = np.asarray(audio)

        if audio.dtype == np.int16:
            return audio.astype(np.float32) / 32768.0

        audio = audio.astype(np.float32)

        if audio.size and np.max(np.abs(audio)) > 1.0:
            raise ValueError(
                "Floating-point audio must be normalized to [-1, 1]."
            )

        return audio

    @staticmethod
    def to_mono(audio: np.ndarray) -> np.ndarray:
        """Convert multichannel audio into mono."""

        if audio.ndim == 1:
            return audio

        if audio.ndim == 2:
            return np.mean(audio, axis=1)

        raise ValueError("Audio must be one-dimensional or two-dimensional.")

    def resample(
        self,
        audio: np.ndarray,
        original_sample_rate: int,
    ) -> np.ndarray:
        """Resample audio to the configured target sample rate."""

        if original_sample_rate <= 0:
            raise ValueError("Original sample rate must be positive.")

        if original_sample_rate == self.target_sample_rate:
            return audio

        common_divisor = gcd(
            original_sample_rate,
            self.target_sample_rate,
        )

        up = self.target_sample_rate // common_divisor
        down = original_sample_rate // common_divisor

        return resample_poly(audio, up, down).astype(np.float32)

    @staticmethod
    def normalize(audio: np.ndarray) -> np.ndarray:
        """Normalize audio peak amplitude without changing silence."""

        peak = np.max(np.abs(audio)) if audio.size else 0.0

        if peak == 0:
            return audio

        return audio / peak

    @staticmethod
    def to_int16(audio: np.ndarray) -> np.ndarray:
        """Convert normalized floating-point audio to int16."""

        audio = np.clip(audio, -1.0, 1.0)

        return (audio * 32767).astype(np.int16)

    def process(
        self,
        audio: np.ndarray,
        original_sample_rate: int,
        normalize: bool = False,
    ) -> np.ndarray:
        """
        Prepare audio for Vosk or another 16 kHz speech model.

        Returns:
            Mono, 16 kHz, int16 audio.
        """

        audio = self.to_float32(audio)
        audio = self.to_mono(audio)

        audio = self.resample(
            audio,
            original_sample_rate,
        )

        if normalize:
            audio = self.normalize(audio)

        return self.to_int16(audio)

    @staticmethod
    def rms(audio: np.ndarray) -> float:
        """Calculate the root mean square audio level."""

        audio = AudioProcessor.to_float32(audio)

        if audio.size == 0:
            return 0.0

        return float(np.sqrt(np.mean(np.square(audio))))

    def is_silence(self, audio: np.ndarray) -> bool:
        """Check whether audio is below the configured volume threshold."""

        return self.rms(audio) < self.silence_threshold
