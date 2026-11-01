"""Terminal interface for the basic voice assistant."""

from modules.basic_agent.services.stt_service import STTService
from modules.basic_agent.services.llm_service import LLMService
from modules.basic_agent.services.tts_service import TTSService


class VoiceAssistant:
    def __init__(self):
        self.stt = STTService()
        self.llm = LLMService()
        self.tts = TTSService()

    def run(self):
        print("\nVoice agent is ready!")
        print("Speak clearly into your microphone.\n")

        while True:
            try:
                print(
                    "Press Enter to speak (Ctrl+C to exit)...",
                    flush=True,
                )
                input()

                transcript = self.stt.record_and_transcribe()

                if not transcript:
                    print("No speech recognized. Please try again.")
                    continue

                print(f"You: {transcript}")

                if transcript.lower().strip(" .!?") in {
                    "exit", "quit", "goodbye"
                }:
                    self.tts.speak("Goodbye! Talk to you later.")
                    break

                print("Generating response...")

                try:
                    answer = self.llm.generate_response(transcript)
                except Exception as exc:
                    print(
                        f"LLM error: {type(exc).__name__}: {exc}"
                    )
                    answer = (
                        "I'm having trouble generating a response. "
                        "Please try again."
                    )

                print(f"Assistant: {answer}")
                self.tts.speak(answer)

            except KeyboardInterrupt:
                print("\nVoice agent stopped.")
                break

            except Exception as exc:
                print(
                    f"Voice agent error: {type(exc).__name__}: {exc}"
                )
                print("Please check your microphone and settings.")

