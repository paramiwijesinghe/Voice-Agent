
import pyttsx3


class TTSService:
    def __init__(self):
        print("Text-to-speech is ready.")
        self.rate = 175
        self.volume = 1.0

    def speak(self, text: str) -> None:
        # Recreate the Windows SAPI engine for each turn.  A reused
        # pyttsx3 engine can become silent after its first runAndWait().
        engine = pyttsx3.init()
        try:
            engine.setProperty("rate", self.rate)
            engine.setProperty("volume", self.volume)
            engine.say(text)
            engine.runAndWait()
        finally:
            # Release the completed SAPI queue before the next recording.
            engine.stop()
