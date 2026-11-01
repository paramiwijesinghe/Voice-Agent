"""LiveKit Agent runner implementation."""

import logging
import sys
from typing import Any

from core.config import config
from core.constants import AgentMode
from domain.interfaces.agent_runner import BaseAgentRunner

logger = logging.getLogger("livekit-agent-runner")


class LiveKitAgentRunner(BaseAgentRunner):
    """Runner for the LiveKit Real-Time WebRTC Voice Agent."""

    def __init__(self):
        self._server = None

    def setup_server(self):
        """Configure and register LiveKit AgentServer and session entrypoint."""
        try:
            from livekit.agents import (
                AgentServer,
                AgentSession,
                JobContext,
                TurnHandlingOptions,
                inference,
                room_io,
            )
            from livekit.plugins import ai_coustics
        except ImportError as exc:
            raise ImportError(
                "LiveKit dependencies are not installed. "
                "Please run: pip install -r requirements.txt\n"
                f"Original error: {exc}"
            ) from exc

        from modules.livekit_agent.agent import DefaultAgent

        server = AgentServer()

        @server.rtc_session(agent_name=config.LIVEKIT_AGENT_NAME)
        async def entrypoint(ctx: JobContext):
            logger.info("New LiveKit RTC session initiated: %s", ctx.room.name)

            session = AgentSession(
                stt=inference.STT(
                    model=config.LIVEKIT_STT_MODEL,
                    language=config.LIVEKIT_STT_LANGUAGE,
                ),
                llm=inference.LLM(
                    model=config.LIVEKIT_LLM_MODEL,
                ),
                tts=inference.TTS(
                    model=config.LIVEKIT_TTS_MODEL,
                    voice=config.LIVEKIT_TTS_VOICE,
                    language=config.LIVEKIT_TTS_LANGUAGE,
                ),
                turn_handling=TurnHandlingOptions(
                    turn_detection=inference.TurnDetector(),
                    preemptive_generation={"enabled": True},
                ),
                vad=inference.VAD(),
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

        self._server = server
        return server

    def run(self, *args: Any, **kwargs: Any) -> None:
        """Start LiveKit Agent Worker via livekit.agents.cli."""
        config.validate(AgentMode.LIVEKIT)
        logger.info(
            "Starting LiveKit Agent Worker (agent_name: '%s')...",
            config.LIVEKIT_AGENT_NAME,
        )

        server = self.setup_server()

        from livekit.agents import cli
        # Pass through any CLI arguments (e.g. 'dev', 'start', 'connect')
        cli.run_app(server)

