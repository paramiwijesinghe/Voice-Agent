"""Core constants for the Voice Agent application."""

from enum import Enum


class AgentMode(str, Enum):
    """Execution mode for the voice agent application."""
    BASIC = "basic"
    LIVEKIT = "livekit"

