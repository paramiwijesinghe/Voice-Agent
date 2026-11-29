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
    import json
    from livekit.agents import AgentSession, inference, room_io
    from livekit.plugins import ai_coustics
    from domain.models.evaluation import TranscriptTurn
    from modules.evaluation import evaluation_service, report_repository
    from modules.livekit_agent.session_store import get_session_jd

    logger.info("New LiveKit RTC session initiated: %s", ctx.room.name)

    # 1. Resolve Target Job Description and Candidate Info
    job_title = None
    job_description = None
    candidate_name = "Candidate"

    # Try resolving from LiveKit Job metadata first
    job_obj = getattr(ctx, "job", None)
    raw_meta = getattr(job_obj, "metadata", None) if job_obj else None
    if raw_meta:
        try:
            meta = json.loads(raw_meta)
            job_title = meta.get("job_title")
            job_description = meta.get("job_description")
            candidate_name = meta.get("candidate_name") or "Candidate"
        except Exception as e:
            logger.debug("Failed parsing job metadata: %s", e)

    # Fallback to backend session store
    if not job_title or not job_description:
        stored = get_session_jd(ctx.room.name)
        if stored:
            job_title = job_title or stored.get("job_title")
            job_description = job_description or stored.get("job_description")
            candidate_name = candidate_name or stored.get("candidate_name") or "Candidate"

    logger.info(
        "Configuring AI Interviewer for Room '%s' | Role: '%s' | Candidate: '%s'",
        ctx.room.name,
        job_title or "Standard Role",
        candidate_name,
    )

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
    transcript_turns = []

    # Listen to committed user and agent speech events if supported by session
    try:
        @session.on("user_speech_committed")
        def on_user_speech(msg: Any):
            text = getattr(msg, "content", str(msg))
            if text and text.strip():
                transcript_turns.append(TranscriptTurn(role="user", content=text.strip()))

        @session.on("agent_speech_committed")
        def on_agent_speech(msg: Any):
            text = getattr(msg, "content", str(msg))
            if text and text.strip():
                transcript_turns.append(TranscriptTurn(role="assistant", content=text.strip()))
    except Exception as exc:
        logger.debug("Could not attach speech event listeners: %s", exc)

    agent = DefaultAgent(
        job_title=job_title,
        job_description=job_description,
        candidate_name=candidate_name,
    )

    try:
        await session.start(
            agent=agent,
            room=ctx.room,
            room_options=room_io.RoomOptions(
                audio_input=room_io.AudioInputOptions(
                    noise_cancellation=ai_coustics.audio_enhancement(
                        model=ai_coustics.EnhancerModel.QUAIL_VF_S,
                    ),
                ),
            ),
        ),
    )
        )
    finally:
        # Check if agent or session has conversation items
        try:
            conv = getattr(session, "conversation", None)
            if conv and hasattr(conv, "item_list"):
                for item in conv.item_list:
                    role = getattr(item, "role", "assistant")
                    text = getattr(item, "content", "")
                    if text and text.strip():
                        transcript_turns.append(TranscriptTurn(role=role, content=str(text).strip()))
        except Exception:
            pass

        # Trigger evaluation report generation against the specific JD
        try:
            logger.info("Evaluating interview for room '%s' (%d turns captured)...", ctx.room.name, len(transcript_turns))
            report = await evaluation_service.evaluate_interview(
                transcript=transcript_turns,
                session_id=ctx.room.name,
                candidate_name=candidate_name,
                job_role=job_title or "Target Role",
                job_description=job_description,
            )
            report_repository.save(report)
            logger.info(
                "Interview Evaluation Report ready for room '%s' - Score: %d | Recommendation: %s",
                ctx.room.name,
                report.overall_score,
                report.recommendation,
            )
        except Exception as eval_exc:
            logger.error("Failed to generate evaluation report for room '%s': %s", ctx.room.name, eval_exc)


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


def start_livekit_web_server():
    """Start web UI server for LiveKit testing in a background daemon thread."""
    try:
        import uvicorn
        logger.info(
            "LiveKit web UI server ready at: http://%s:%s",
            "localhost" if config.SERVER_HOST == "0.0.0.0" else config.SERVER_HOST,
            config.SERVER_PORT,
        )
        uvicorn.run(
            "modules.livekit_agent.web_server:app",
            host=config.SERVER_HOST,
            port=config.SERVER_PORT,
            log_level="warning",
        )
    except Exception as exc:
        logger.warning("Could not start LiveKit web server: %s", exc)


class LiveKitAgentRunner(BaseAgentRunner):
    """Runner for the LiveKit Real-Time WebRTC Voice Agent."""

    def run(self, *args: Any, **kwargs: Any) -> None:
        """Start LiveKit Agent Worker via livekit.agents.cli and optional Web UI."""
        config.validate(AgentMode.LIVEKIT)

        global server
        if server is None:
            server = create_agent_server()

        # Start Web UI on port 8000 in background daemon thread
        import threading
        web_thread = threading.Thread(target=start_livekit_web_server, daemon=True)
        web_thread.start()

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
