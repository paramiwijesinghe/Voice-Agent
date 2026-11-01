"""Root configuration proxy for backward compatibility.

All configuration logic resides in `core.config`.
"""

from core.config import config, AppConfig
from core.constants import AgentMode

# Re-export variables for backward compatibility
BASE_DIR = config.BASE_DIR
SAMPLE_RATE = config.SAMPLE_RATE
RECORD_SECONDS = config.RECORD_SECONDS
WHISPER_MODEL = config.WHISPER_MODEL
RECORDINGS_DIR = config.RECORDINGS_DIR
OPENAI_API_KEY = config.OPENAI_API_KEY
OPENAI_MODEL = config.OPENAI_MODEL
MAX_COMPLETION_TOKENS = config.MAX_COMPLETION_TOKENS
MAX_HISTORY_MESSAGES = config.MAX_HISTORY_MESSAGES
SYSTEM_PROMPT = config.SYSTEM_PROMPT
REASONING_EFFORT = config.REASONING_EFFORT

# LiveKit variables
AGENT_MODE = config.AGENT_MODE
LIVEKIT_URL = config.LIVEKIT_URL
LIVEKIT_API_KEY = config.LIVEKIT_API_KEY
LIVEKIT_API_SECRET = config.LIVEKIT_API_SECRET
LIVEKIT_AGENT_NAME = config.LIVEKIT_AGENT_NAME
LIVEKIT_REALTIME_MODEL = config.LIVEKIT_REALTIME_MODEL
LIVEKIT_REALTIME_VOICE = config.LIVEKIT_REALTIME_VOICE

__all__ = [
    "config",
    "AppConfig",
    "AgentMode",
    "BASE_DIR",
    "SAMPLE_RATE",
    "RECORD_SECONDS",
    "WHISPER_MODEL",
    "RECORDINGS_DIR",
    "OPENAI_API_KEY",
    "OPENAI_MODEL",
    "MAX_COMPLETION_TOKENS",
    "MAX_HISTORY_MESSAGES",
    "SYSTEM_PROMPT",
    "REASONING_EFFORT",
    "AGENT_MODE",
    "LIVEKIT_URL",
    "LIVEKIT_API_KEY",
    "LIVEKIT_API_SECRET",
    "LIVEKIT_AGENT_NAME",
]
