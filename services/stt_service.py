
import sounddevice as sd
from scipy.io.wavfile import write
from faster_whisper import WhisperModel

from config import RECORDINGS_DIR, RECORD_SECONDS, SAMPLE_RATE


class STTService:
    def __init__(self):
        RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)

        print("Loading local speech recognition model...")

        self.model = WhisperModel(
            "tiny",
            device="cpu",
            compute_type="int8",
        )

    def record_and_transcribe(self) -> str:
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

        segments, _ = self.model.transcribe(
            str(audio_path),
            beam_size=1,
        )

        return " ".join(
            segment.text.strip() for segment in segments
        ).strip()