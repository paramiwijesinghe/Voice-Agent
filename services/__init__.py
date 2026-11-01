"""Root services proxy for backward compatibility."""

from modules.basic_agent.services import LLMService, STTService, TTSService

__all__ = ["LLMService", "STTService", "TTSService"]
