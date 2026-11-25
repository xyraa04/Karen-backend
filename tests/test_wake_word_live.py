
from app.speech.micro_phone import Microphone
from app.speech.wake_word_detector import WakeWordDetector


def main():
    microphone = Microphone(
        sample_rate=16000,
        channels=1,
        block_size=4000,
    )

    detector = WakeWordDetector()

    print("\nKAREN wake-word listener started.")
    print('Say "Hey KAREN" to activate.')
    print("Press Ctrl+C to stop.\n")

    try:
        with microphone:
            while True:
                audio_frame = microphone.read()

                if detector.process_frame(audio_frame):
                    print("\nKAREN ACTIVATED")
                    print("Waiting for the next wake phrase...\n")

    except KeyboardInterrupt:
        print("\nKAREN wake listener stopped.")

    finally:
        microphone.stop()


if __name__ == "__main__":
    main()
