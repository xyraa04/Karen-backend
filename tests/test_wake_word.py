
from app.speech.wake_word_detector import WakeWordDetector


def main():
    detector = WakeWordDetector()

    try:
        while True:
            if detector.listen():
                print("KAREN ACTIVATED")
                print("Waiting for the next wake phrase...\n")

    except KeyboardInterrupt:
        print("\nKAREN wake listener stopped.")


if __name__ == "__main__":
    main()
