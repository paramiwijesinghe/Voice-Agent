import threading
from pathlib import Path
from faster_whisper import WhisperModel

from core.config import config


class STTService:
    def __init__(self):
        config.RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
        print(f"Loading local speech recognition model ({config.WHISPER_MODEL})...")

        self.model = WhisperModel(
            config.WHISPER_MODEL,
            device="cpu",
            compute_type="int8",
        )
        # One transcription at a time (the model is shared by all users).
        self._lock = threading.Lock()

    def transcribe_file(self, audio_path: str) -> str:
        """Transcribe any audio file (wav, webm, ogg, mp4...) to text.

        Used by the web server. faster-whisper decodes the file itself.
        """
        with self._lock:
            segments, _ = self.model.transcribe(
                str(audio_path),
                beam_size=1,
                vad_filter=True,  # ignore silence, avoids made-up text
            )
            return " ".join(
                segment.text.strip() for segment in segments
            ).strip()

    def record_and_transcribe(self) -> str:
        """Terminal mode only: record from a local microphone."""
        # Imported here so the web server works on machines/containers
        # that have no audio hardware or PortAudio.
        import sounddevice as sd
        from scipy.io.wavfile import write

        print(f"Recording for {config.RECORD_SECONDS} seconds. Speak now!")

        audio = sd.rec(
            int(config.RECORD_SECONDS * config.SAMPLE_RATE),
            samplerate=config.SAMPLE_RATE,
            channels=1,
            dtype="int16",
        )
        sd.wait()

        audio_path = config.RECORDINGS_DIR / "latest.wav"
        write(str(audio_path), config.SAMPLE_RATE, audio)

        print("Transcribing audio...")

        return self.transcribe_file(str(audio_path))

