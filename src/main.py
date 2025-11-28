"""Voice-activated assistant with wake word detection."""

import pyaudio
from dotenv import load_dotenv

from src.wake_word import WakeWordDetector
from src.audio import record_with_vad, play_bleep
from src.transcription import transcribe_wav_whisper
from src.llm import ollama_generate_nostream
from src.tts import say

# Load environment variables from .env file
load_dotenv()


def main():
    # Initialize shared PyAudio instance for both wake word detection and recording
    pa = pyaudio.PyAudio()

    # Initialize wake word detector with shared PyAudio instance
    detector = WakeWordDetector(pa, inference_framework="onnx")

    print("Press Ctrl+C to stop.\n")

    try:
        detector.start()

        while True:
            # (A) Wake-Word Detection
            wake_word, score = detector.listen(threshold=0.5)

            if wake_word:
                print(f"Detected wake word: {wake_word} (confidence: {score:.2f})")
                play_bleep()

                # (B) Record speech via WebRTC VAD
                filename = record_with_vad(pa)
                play_bleep()

                # (C) Transcribe the recorded WAV file with Whisper (offline)
                transcribed_text = transcribe_wav_whisper(filename)
                if transcribed_text is not None:
                    print("Transcription:", transcribed_text)
                    answer = ollama_generate_nostream(transcribed_text)
                    say(answer)
                else:
                    print("Could not transcribe audio (silence or error).")
                print("")

                # Play bleep sound after response
                play_bleep()

                # Reset model state after detection
                detector.reset()

    except KeyboardInterrupt:
        print("\nStopping wake word detection...")

    finally:
        # Clean up
        detector.stop()
        pa.terminate()


if __name__ == "__main__":
    main()
