import threading

from faster_whisper import WhisperModel

from config import RECORDINGS_DIR, RECORD_SECONDS, SAMPLE_RATE, WHISPER_MODEL


class STTService:
    def __init__(self):
        RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)

        print(f"Loading local speech recognition model ({WHISPER_MODEL})...")

        self.model = WhisperModel(
            WHISPER_MODEL,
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

        print(f"Recording for {RECORD_SECONDS} seconds. Speak now!")

        audio = sd.rec(
            int(RECORD_SECONDS * SAMPLE_RATE),
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="int16",
        )
        sd.wait()

        audio_path = RECORDINGS_DIR / "latest.wav"
        write(str(audio_path), SAMPLE_RATE, audio)

        print("Transcribing audio...")

        return self.transcribe_file(str(audio_path))
