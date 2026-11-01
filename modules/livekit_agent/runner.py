"""LiveKit Agent runner implementation with RealtimeModel."""

import logging
import sys
from typing import Any

from core.config import config
from core.constants import AgentMode
from domain.interfaces.agent_runner import BaseAgentRunner
from modules.livekit_agent.agent import DefaultAgent

logger = logging.getLogger("livekit-agent-runner")


async def entrypoint(ctx: Any):
    """Top-level entrypoint function (must be picklable for multiprocessing)."""
    from livekit.agents import AgentSession, inference, room_io
    from livekit.plugins import ai_coustics

    logger.info("New LiveKit RTC session initiated: %s", ctx.room.name)

    session = AgentSession(
        llm=inference.RealtimeModel(
            model=config.LIVEKIT_REALTIME_MODEL,
            voice=config.LIVEKIT_REALTIME_VOICE,
        ),
    )

    await session.start(
        agent=DefaultAgent(),
        room=ctx.room,
        room_options=room_io.RoomOptions(
            audio_input=room_io.AudioInputOptions(
                noise_cancellation=ai_coustics.audio_enhancement(
                    model=ai_coustics.EnhancerModel.QUAIL_VF_S,
                ),
            ),
        ),
    )


def create_agent_server():
    """Create and configure the AgentServer with the top-level entrypoint."""
    try:
        from livekit.agents import AgentServer
    except ImportError as exc:
        raise ImportError(
            "LiveKit dependencies are not installed. "
            "Please run: pip install -r requirements.txt\n"
            f"Original error: {exc}"
        ) from exc

    srv = AgentServer()
    srv.rtc_session(agent_name=config.LIVEKIT_AGENT_NAME)(entrypoint)
    return srv


# Module-level server instance
server = None


class LiveKitAgentRunner(BaseAgentRunner):
    """Runner for the LiveKit Real-Time WebRTC Voice Agent."""

    def run(self, *args: Any, **kwargs: Any) -> None:
        """Start LiveKit Agent Worker via livekit.agents.cli."""
        config.validate(AgentMode.LIVEKIT)

        global server
        if server is None:
            server = create_agent_server()

        logger.info(
            "Starting LiveKit Agent Worker (agent_name: '%s', model: '%s', voice: '%s')...",
            config.LIVEKIT_AGENT_NAME,
            config.LIVEKIT_REALTIME_MODEL,
            config.LIVEKIT_REALTIME_VOICE,
        )

        from livekit.agents import cli

        # If no arguments were passed (e.g. Docker running 'python main.py'), default to 'start'
        if len(sys.argv) <= 1:
            sys.argv.append("start")

        cli.run_app(server)
