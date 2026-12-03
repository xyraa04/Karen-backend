
import queue
from typing import Optional

import numpy as np
import sounddevice as sd


class Microphone:
    """
    Captures audio from the system microphone.

    Audio format:
        Sample rate: 16000 Hz
        Channels: 1 (mono)
        Data type: int16
    """

    def __init__(
        self,
        sample_rate: int = 16000,
        channels: int = 1,
        block_size: int = 4000,
        device: Optional[int] = None,
        queue_size: int = 8,
    ):
        if queue_size < 1:
            raise ValueError("queue_size must be at least 1")

        self.sample_rate = sample_rate
        self.channels = channels
        self.block_size = block_size
        self.device = device

        self.audio_queue: queue.Queue[np.ndarray] = queue.Queue(
            maxsize=queue_size
        )

        self.stream = None
        self.is_running = False
        self.dropped_frames = 0

    def _audio_callback(self, indata, frames, time_info, status):
        """Called whenever new microphone audio arrives."""

        if status:
            print(f"Microphone warning: {status}")

        audio_frame = indata.copy()

        try:
            self.audio_queue.put_nowait(audio_frame)

        except queue.Full:
            # Remove the oldest frame to make room for fresh audio.
            try:
                self.audio_queue.get_nowait()
            except queue.Empty:
                pass

            self.dropped_frames += 1

            try:
                self.audio_queue.put_nowait(audio_frame)
            except queue.Full:
                self.dropped_frames += 1

    def clear_queue(self) -> int:
        """Remove all buffered audio frames."""

        removed = 0

        while True:
            try:
                self.audio_queue.get_nowait()
                removed += 1

            except queue.Empty:
                return removed

    def start(self):
        """Open microphone and start capturing audio."""

        if self.is_running:
            return

        self.clear_queue()

        self.stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=self.channels,
            dtype="int16",
            blocksize=self.block_size,
            device=self.device,
            callback=self._audio_callback,
        )

        try:
            self.stream.start()

        except Exception:
            self.stream.close()
            self.stream = None
            raise

        self.is_running = True

        print("Microphone started.")

    def read(self, timeout: Optional[float] = None) -> np.ndarray:
        """Read the next audio frame."""

        if not self.is_running:
            raise RuntimeError("Microphone is not running.")

        try:
            return self.audio_queue.get(timeout=timeout)

        except queue.Empty as exc:
            raise TimeoutError(
                "No microphone audio received in time."
            ) from exc

    def stop(self):
        """Stop and release microphone."""

        if self.stream is not None:
            try:
                self.stream.stop()
            finally:
                self.stream.close()
                self.stream = None

        self.is_running = False
        self.clear_queue()

        print("Microphone stopped.")

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.stop()
