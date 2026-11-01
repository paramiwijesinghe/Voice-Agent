"""LiveKit DefaultAgent implementation for AI Interviewer."""

import logging
from typing import Optional

try:
    from livekit.agents import Agent
    from livekit.agents.beta.tools import EndCallTool
except ImportError:
    # Safe fallback if livekit-agents is not yet installed in the current environment
    Agent = object
    EndCallTool = None

from modules.livekit_agent.prompts import (
    INTERVIEWER_INSTRUCTIONS,
    GREETING_INSTRUCTIONS,
    END_CALL_INSTRUCTIONS,
)

logger = logging.getLogger("livekit-interviewer-agent")


class DefaultAgent(Agent):
    """AI Interviewer Agent running within LiveKit AgentSession."""

    def __init__(self, instructions: Optional[str] = None) -> None:
        if Agent is object:
            raise ImportError(
                "The 'livekit-agents' package is required to instantiate DefaultAgent. "
                "Please install dependencies with: pip install -r requirements.txt"
            )

        tools = []
        if EndCallTool is not None:
            tools.append(
                EndCallTool(
                    extra_description="",
                    end_instructions=END_CALL_INSTRUCTIONS,
                    delete_room=False,
                )
            )

        super().__init__(
            instructions=instructions or INTERVIEWER_INSTRUCTIONS,
            tools=tools,
        )

    async def on_enter(self):
        """Trigger initial greeting when the agent enters the room."""
        logger.info("Agent entered room. Generating greeting...")
        await self.session.generate_reply(
            instructions=GREETING_INSTRUCTIONS,
            allow_interruptions=True,
        )

