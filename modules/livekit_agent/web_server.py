"""FastAPI Web server for LiveKit Agent mode.

Provides:
- Web UI serving (static/index.html)
- Token generation endpoint for connecting browser to LiveKit rooms (/api/livekit/token)
- Mode and status inspection endpoints
"""

import logging
import uuid
from pathlib import Path
try:
    from fastapi import FastAPI, HTTPException, Query
    from fastapi.responses import FileResponse
except ImportError:
    FastAPI = None
    HTTPException = Exception
    Query = lambda default=None, **kwargs: default
    FileResponse = None

from core.config import config

logger = logging.getLogger("livekit-web-server")
STATIC_DIR = config.BASE_DIR / "static"

if FastAPI is not None:
    app = FastAPI(title="LiveKit Voice Agent Web Server")


    @app.get("/")
    async def index():
        """Serve the web UI."""
        return FileResponse(STATIC_DIR / "index.html")


    @app.get("/health")
    async def health():
        """Health check endpoint."""
        return {"status": "ok", "mode": "livekit", "agent_name": config.LIVEKIT_AGENT_NAME}


    @app.get("/api/mode")
    async def get_mode():
        """Return active agent mode and configuration."""
        return {
            "mode": "livekit",
            "agent_name": config.LIVEKIT_AGENT_NAME,
            "livekit_url": config.LIVEKIT_URL,
            "realtime_model": config.LIVEKIT_REALTIME_MODEL,
            "realtime_voice": config.LIVEKIT_REALTIME_VOICE,
        }


    @app.get("/api/reports")
    async def list_reports():
        """List all generated interview evaluation reports."""
        from modules.evaluation import report_repository
        return [r.model_dump() for r in report_repository.list_all()]


    @app.get("/api/reports/{session_id}")
    async def get_report(session_id: str):
        """Retrieve evaluation report by session ID."""
        from modules.evaluation import report_repository
        report = report_repository.get_by_session_id(session_id) or report_repository.get_by_id(session_id)
        if not report:
            raise HTTPException(status_code=404, detail="Interview evaluation report not found.")
        return report.model_dump()


    @app.post("/api/reports/evaluate")
    async def evaluate_session(payload: dict):
        """Evaluate an interview transcript and save the report."""
        from domain.models.evaluation import TranscriptTurn
        from modules.evaluation import evaluation_service, report_repository

        session_id = payload.get("session_id") or f"manual-{uuid.uuid4().hex[:8]}"
        candidate_name = payload.get("candidate_name") or "Candidate"
        job_role = payload.get("job_role") or "General Interview"
        raw_turns = payload.get("transcript") or []

        turns = [
            TranscriptTurn(
                role=t.get("role", "user"),
                content=t.get("content", ""),
            )
            for t in raw_turns
        ]

        report = await evaluation_service.evaluate_interview(
            transcript=turns,
            session_id=session_id,
            candidate_name=candidate_name,
            job_role=job_role,
        )
        report_repository.save(report)
        return report.model_dump()


    @app.get("/api/livekit/token")
    async def get_token(
        room: str = Query(None, description="Room name"),
        identity: str = Query(None, description="Participant identity"),
    ):
        """Generate a participant access token for LiveKit WebRTC connection."""
        if not config.LIVEKIT_URL or not config.LIVEKIT_API_KEY or not config.LIVEKIT_API_SECRET:
            raise HTTPException(
                status_code=500,
                detail="LiveKit credentials are not properly configured in .env",
            )

        try:
            from livekit import api
        except ImportError as exc:
            raise HTTPException(
                status_code=500,
                detail=f"livekit package not installed: {exc}",
            )

        room_name = room or f"interview-{uuid.uuid4().hex[:8]}"
        participant_identity = identity or f"candidate-{uuid.uuid4().hex[:6]}"

        token = (
            api.AccessToken(config.LIVEKIT_API_KEY, config.LIVEKIT_API_SECRET)
            .with_identity(participant_identity)
            .with_name("Candidate")
            .with_grants(
                api.VideoGrants(
                    room_join=True,
                    room=room_name,
                    can_publish=True,
                    can_subscribe=True,
                )
            )
        )

        jwt_token = token.to_jwt()

        # Explicitly dispatch our registered agent worker to this room
        try:
            lkapi = api.LiveKitAPI(
                url=config.LIVEKIT_URL,
                api_key=config.LIVEKIT_API_KEY,
                api_secret=config.LIVEKIT_API_SECRET,
            )
            try:
                dispatch = await lkapi.agent_dispatch.create_dispatch(
                    api.CreateAgentDispatchRequest(
                        agent_name=config.LIVEKIT_AGENT_NAME,
                        room=room_name,
                    )
                )
                logger.info(
                    "Dispatched agent '%s' to room '%s' (dispatch ID: %s)",
                    config.LIVEKIT_AGENT_NAME,
                    room_name,
                    dispatch.id,
                )
            finally:
                await lkapi.aclose()
        except Exception as exc:
            logger.warning("Agent dispatch request failed: %s", exc)

        return {
            "token": jwt_token,
            "url": config.LIVEKIT_URL,
            "room": room_name,
            "identity": participant_identity,
        }
else:
    app = None
