"""Audio recording module with Voice Activity Detection."""

import pyaudio
import webrtcvad
import wave
import datetime
import simpleaudio as sa


def play_bleep():
    """Play the bleep sound effect."""
    wave_obj = sa.WaveObject.from_wave_file("sounds/bleep.wav")
    wave_obj.play()


def record_with_vad(pa, silence_ms=1500):
    """
    Record from the default microphone using webrtcvad to detect speech.
    Stop recording when user has been silent for 'silence_ms' milliseconds.
    Returns the filename of the recorded WAV file.
    """

    # Setup VAD
    vad = webrtcvad.Vad()
    vad.set_mode(3)  # 3 = most aggressive about filtering out non-speech

    # PyAudio settings
    sample_rate = 16000
    channels = 1
    sample_format = pyaudio.paInt16

    # We'll capture 20 ms frames => 20ms * 16kHz = 320 samples
    frame_duration_ms = 20
    frame_size = int(sample_rate * (frame_duration_ms / 1000.0))  # 320
    chunk = frame_size  # We'll read 320 samples per chunk

    record_stream = pa.open(
        rate=sample_rate,
        channels=channels,
        format=sample_format,
        input=True,
        frames_per_buffer=chunk
    )

    print("Recording... (speak now)")
    frames = []

    # Convert silence_ms to number of consecutive silent frames
    # e.g., 2000 ms / 20 ms per frame = 100 consecutive silent frames
    silence_frame_threshold = int(silence_ms / frame_duration_ms)
    silent_frames = 0

    while True:
        data = record_stream.read(chunk, exception_on_overflow=False)
        frames.append(data)

        # Check if this chunk contains speech
        is_speech = vad.is_speech(data, sample_rate)
        if is_speech:
            silent_frames = 0
        else:
            silent_frames += 1

        if silent_frames >= silence_frame_threshold:
            # Stop if we've encountered enough consecutive silent frames
            break

    record_stream.stop_stream()
    record_stream.close()

    # Save recorded frames to WAV
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"recordings/recorded_{timestamp}.wav"

    wf = wave.open(filename, "wb")
    wf.setnchannels(channels)
    wf.setsampwidth(pa.get_sample_size(sample_format))
    wf.setframerate(sample_rate)
    wf.writeframes(b"".join(frames))
    wf.close()

    print(f"Stopped recording. Saved to {filename}")
    return filename
