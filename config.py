
import os
from pathlib import Path

from dotenv import load_dotenv

# Project root directory
BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

# Audio settings
SAMPLE_RATE = 16000
RECORD_SECONDS = 6

# File settings
RECORDINGS_DIR = BASE_DIR / "recordings"

# LLM settings
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-5-mini")

# Assistant settings
MAX_COMPLETION_TOKENS = 300
MAX_HISTORY_MESSAGES = 10
SYSTEM_PROMPT = (
    "You are a friendly personal voice assistant. "
    "Give clear, concise, natural-sounding answers. "
    "If you do not know something, say so."
)

if not OPENAI_API_KEY:
    raise RuntimeError(
        "OPENAI_API_KEY is missing. Please configure it in your .env file."
    )