
import pyttsx3


class TTSService:
    def __init__(self):
        print("Initializing text-to-speech...")

        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", 175)
        self.engine.setProperty("volume", 1.0)

    def speak(self, text: str) -> None:
        self.engine.say(text)
        self.engine.runAndWait()