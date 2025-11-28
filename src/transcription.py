"""Speech transcription module using MLX Whisper."""

import time
import mlx_whisper


def transcribe_wav_whisper(filename):
    """
    Transcribe the given WAV file using mlx-whisper locally.
    Returns the recognized text or None if transcription fails.
    """
    try:
        start_time = time.time()
        text = mlx_whisper.transcribe(filename, path_or_hf_repo="mlx-community/whisper-small-mlx")["text"]
        # text = mlx_whisper.transcribe(filename, path_or_hf_repo="mlx-community/whisper-large-v3-turbo")["text"]
        elapsed_time = time.time() - start_time
        print(f"Transcription completed in {elapsed_time:.2f} seconds: {text.strip()}")

        # Clean up text or handle edge cases
        if text.strip():
            return text.strip()
        else:
            return None

    except Exception as e:
        print(f"Error during Whisper transcription: {e}")
        return None
