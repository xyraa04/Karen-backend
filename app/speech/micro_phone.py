
import queue
from typing import Optional

import numpy as np
import sounddevice as sd


class Microphone:
    """
    Captures audio from the system microphone.

    Audio format:
        Sample rate: 16000 Hz by default
        Channels: 1 (mono)
        Data type: int16
    """

    def __init__(
        self,
        sample_rate: int = 16000,
        channels: int = 1,
        block_size: int = 4000,
        device: Optional[int] = None,
        queue_size: int = 32,
    ):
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

    def _audio_callback(self, indata, frames, time, status):
        """Called by sounddevice whenever a new audio frame arrives."""

        if status:
            print(f"Microphone warning: {status}")

        audio_frame = indata.copy()

        try:
            self.audio_queue.put_nowait(audio_frame)
        except queue.Full:
            # Never block the audio callback.
            self.dropped_frames += 1

    def start(self):
        """Open the microphone and start capturing audio."""

        if self.is_running:
            return

        # Discard stale frames from a previous session.
        while not self.audio_queue.empty():
            try:
                self.audio_queue.get_nowait()
            except queue.Empty:
                break

        self.stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=self.channels,
            dtype="int16",
            blocksize=self.block_size,
            device=self.device,
            callback=self._audio_callback,
        )

        self.stream.start()
        self.is_running = True

        print("Microphone started.")

    def read(self, timeout: Optional[float] = None) -> np.ndarray:
        """
        Return the next captured audio frame.

        timeout:
            Maximum seconds to wait. None means wait indefinitely.
        """

        if not self.is_running:
            raise RuntimeError("Microphone is not running.")

        try:
            return self.audio_queue.get(timeout=timeout)
        except queue.Empty as exc:
            raise TimeoutError(
                "No microphone audio received in time."
            ) from exc

    def stop(self):
        """Stop and release the microphone."""

        if self.stream is not None:
            self.stream.stop()
            self.stream.close()
            self.stream = None

        self.is_running = False
        print("Microphone stopped.")

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.stop()
