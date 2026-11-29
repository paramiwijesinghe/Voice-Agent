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
    build_interviewer_instructions,
    build_greeting_instructions,
)

logger = logging.getLogger("livekit-interviewer-agent")


class DefaultAgent(Agent):
    """AI Interviewer Agent running within LiveKit AgentSession."""

    def __init__(self, instructions: Optional[str] = None) -> None:
    def __init__(
        self,
        instructions: Optional[str] = None,
        job_title: Optional[str] = None,
        job_description: Optional[str] = None,
        candidate_name: Optional[str] = None,
    ) -> None:
        if Agent is object:
            raise ImportError(
                "The 'livekit-agents' package is required to instantiate DefaultAgent. "
                "Please install dependencies with: pip install -r requirements.txt"
            )

        self.job_title = job_title
        self.job_description = job_description
        self.candidate_name = candidate_name

        tools = []
        if EndCallTool is not None:
            tools.append(
                EndCallTool(
                    extra_description="",
                    end_instructions=END_CALL_INSTRUCTIONS,
                    delete_room=False,
                )
            )

        if instructions:
            custom_instructions = instructions
        elif job_title or job_description:
            custom_instructions = build_interviewer_instructions(
                job_title=job_title,
                job_description=job_description,
                candidate_name=candidate_name,
            )
        else:
            custom_instructions = INTERVIEWER_INSTRUCTIONS

        super().__init__(
            instructions=instructions or INTERVIEWER_INSTRUCTIONS,
            instructions=custom_instructions,
            tools=tools,
        )

    async def on_enter(self):
        """Trigger initial greeting when the agent enters the room."""
        logger.info("Agent entered room. Generating greeting...")
        """Trigger initial greeting tailored to the candidate and role."""
        logger.info(
            "Agent entered room. Generating tailored greeting for role '%s'...",
            self.job_title or "standard interview",
        )
        greeting = build_greeting_instructions(
            job_title=self.job_title,
            candidate_name=self.candidate_name,
        )
        await self.session.generate_reply(
            instructions=GREETING_INSTRUCTIONS,
            instructions=greeting,
            allow_interruptions=True,
        )

