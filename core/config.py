"""Configuration management for Voice Agent.

Loads environment variables from .env and .env.local, enforces validation,
and separates basic agent vs LiveKit agent settings cleanly.
"""

import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

from core.constants import AgentMode

BASE_DIR = Path(__file__).resolve().parent.parent

# Load local overrides first if available, then fallback to .env
if (BASE_DIR / ".env.local").exists():
    load_dotenv(BASE_DIR / ".env.local")
load_dotenv(BASE_DIR / ".env")


class AppConfig:
    """Application configuration container."""

    def __init__(self):
        # Mode: 'basic' or 'livekit'
        raw_mode = os.getenv("AGENT_MODE", AgentMode.BASIC.value).strip().lower()
        self.AGENT_MODE = AgentMode.LIVEKIT if raw_mode == "livekit" else AgentMode.BASIC

        # Directories
        self.BASE_DIR = BASE_DIR
        self.RECORDINGS_DIR = BASE_DIR / "recordings"
        self.REPORTS_DIR = BASE_DIR / "reports"
        self.REPORTS_DIR.mkdir(parents=True, exist_ok=True)

        # Web Server Settings
        self.SERVER_HOST = os.getenv("SERVER_HOST", "0.0.0.0")
        self.SERVER_PORT = int(os.getenv("SERVER_PORT", "8000"))
        self.LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

        # --- Basic Agent Settings ---
        self.OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
        self.OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base")
        self.SAMPLE_RATE = int(os.getenv("SAMPLE_RATE", "16000"))
        self.RECORD_SECONDS = int(os.getenv("RECORD_SECONDS", "6"))
        self.MAX_COMPLETION_TOKENS = int(os.getenv("MAX_COMPLETION_TOKENS", "1000"))
        self.MAX_HISTORY_MESSAGES = int(os.getenv("MAX_HISTORY_MESSAGES", "10"))
        self.REASONING_EFFORT = os.getenv("REASONING_EFFORT", "")
        self.SYSTEM_PROMPT = os.getenv(
            "SYSTEM_PROMPT",
            (
                "You are a friendly personal voice assistant. "
                "Give clear, concise, natural-sounding answers. "
                "If you do not know something, say so."
            ),
        )

        # --- LiveKit Agent Settings ---
        self.LIVEKIT_URL = os.getenv("LIVEKIT_URL")
        self.LIVEKIT_API_KEY = os.getenv("LIVEKIT_API_KEY")
        self.LIVEKIT_API_SECRET = os.getenv("LIVEKIT_API_SECRET")
        self.LIVEKIT_AGENT_NAME = os.getenv("LIVEKIT_AGENT_NAME", "cv-interviewer-119b")
        
        # Realtime Model Settings
        self.LIVEKIT_REALTIME_MODEL = os.getenv("LIVEKIT_REALTIME_MODEL", "google/gemini-3.8-live")
        self.LIVEKIT_REALTIME_VOICE = os.getenv("LIVEKIT_REALTIME_VOICE", "Puck")

        # Legacy Pipeline Settings (STT / LLM / TTS fallback)
        self.LIVEKIT_STT_MODEL = os.getenv("LIVEKIT_STT_MODEL", "assemblyai/universal-streaming")
        self.LIVEKIT_STT_LANGUAGE = os.getenv("LIVEKIT_STT_LANGUAGE", "en")
        self.LIVEKIT_LLM_MODEL = os.getenv("LIVEKIT_LLM_MODEL", "google/gemma-4-31b-it")
        self.LIVEKIT_TTS_MODEL = os.getenv("LIVEKIT_TTS_MODEL", "cartesia/sonic-3")
        self.LIVEKIT_TTS_VOICE = os.getenv("LIVEKIT_TTS_VOICE", "a167e0f3-df7e-4d52-a9c3-f949145efdab")
        self.LIVEKIT_TTS_LANGUAGE = os.getenv("LIVEKIT_TTS_LANGUAGE", "en-US")

    def validate(self, mode: Optional[AgentMode] = None) -> None:
        """Validate required secrets based on the target execution mode."""
        active_mode = mode or self.AGENT_MODE

        if active_mode == AgentMode.BASIC:
            if not self.OPENAI_API_KEY:
                raise ValueError(
                    "OPENAI_API_KEY is missing in your .env file. "
                    "It is required when running in 'basic' agent mode."
                )

        elif active_mode == AgentMode.LIVEKIT:
            missing_lk = []
            if not self.LIVEKIT_URL:
                missing_lk.append("LIVEKIT_URL")
            if not self.LIVEKIT_API_KEY:
                missing_lk.append("LIVEKIT_API_KEY")
            if not self.LIVEKIT_API_SECRET:
                missing_lk.append("LIVEKIT_API_SECRET")

            if missing_lk:
                raise ValueError(
                    f"LiveKit credentials missing in your .env file: {', '.join(missing_lk)}. "
                    "These are required when running in 'livekit' agent mode."
                )


# Singleton instance
config = AppConfig()

