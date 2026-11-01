"""Terminal assistant proxy for backward compatibility.

Re-exports `VoiceAssistant` from `modules.basic_agent.terminal_app`.
"""

from modules.basic_agent.terminal_app import VoiceAssistant

__all__ = ["VoiceAssistant"]
