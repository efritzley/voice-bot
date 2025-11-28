"""Wake word detection wrapper using OpenWakeWord."""

import pyaudio
import numpy as np
from openwakeword.model import Model


class WakeWordDetector:
    """Wrapper for OpenWakeWord detection logic."""
    
    def __init__(self, pa: pyaudio.PyAudio, inference_framework: str = "onnx"):
        """Initialize the wake word detector.
        
        Args:
            pa: PyAudio instance to use for audio streaming
            inference_framework: Framework to use for inference (default: "onnx")
        """
        print("Loading OpenWakeWord model...")
        self.model = Model(inference_framework=inference_framework)
        
        # OpenWakeWord uses 16kHz sample rate
        self.sample_rate = 16000
        # OpenWakeWord processes 80ms chunks (1280 samples at 16kHz)
        self.chunk_size = 1280
        
        self.pa = pa
        self.stream = None
        
    def start(self):
        """Start the audio stream for wake word detection."""
        self.stream = self.pa.open(
            rate=self.sample_rate,
            channels=1,
            format=pyaudio.paInt16,
            input=True,
            frames_per_buffer=self.chunk_size
        )
        print("Listening for wake word(s):", ", ".join(self.model.models.keys()))
        
    def listen(self, threshold: float = 0.5) -> tuple[str | None, float]:
        """Listen for a single chunk and check for wake word detection.
        
        Args:
            threshold: Detection confidence threshold (default: 0.5)
            
        Returns:
            Tuple of (wake_word, score) if detected, otherwise (None, 0.0)
        """
        if self.stream is None:
            raise RuntimeError("Stream not started. Call start() first.")
            
        # Read audio chunk
        audio_data = self.stream.read(self.chunk_size, exception_on_overflow=False)
        
        # Convert bytes to numpy array (int16)
        audio_array = np.frombuffer(audio_data, dtype=np.int16)
        
        # Get predictions from OpenWakeWord
        predictions = self.model.predict(audio_array)
        
        # Check if any wake word was detected
        for wake_word, score in predictions.items():
            if score > threshold:
                return wake_word, score
                
        return None, 0.0
    
    def reset(self):
        """Reset the model state after detection."""
        self.model.reset()
        
    def stop(self):
        """Stop and clean up the audio stream.
        
        Note: Does not terminate the PyAudio instance since it may be shared.
        """
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        
    def __enter__(self):
        """Context manager entry."""
        self.start()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.stop()
