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


    @app.get("/api/jd/templates")
    async def get_jd_templates():
        """Provide standard pre-configured Job Description templates for quick testing."""
        return [
            {
                "id": "python-ai",
                "name": "Senior Python & AI Engineer",
                "job_title": "Senior Python & AI Engineer",
                "job_description": (
                    "Responsibilities:\n"
                    "- Design and build production-grade asynchronous microservices using Python, FastAPI, and Docker.\n"
                    "- Integrate real-time AI and multimodal voice workflows using LangChain, OpenAI, and WebRTC (LiveKit).\n"
                    "- Enforce Clean Architecture, test-driven development, and high concurrency best practices.\n"
                    "- Optimize latency in streaming audio, speech-to-text, and real-time LLM inference pipelines.\n\n"
                    "Requirements:\n"
                    "- 5+ years of experience in Python software engineering.\n"
                    "- Deep understanding of asyncio, concurrency, WebSockets, and distributed systems.\n"
                    "- Hands-on experience with LLM orchestration (LangChain), prompt engineering, and voice agents.\n"
                    "- Solid understanding of Docker, containerization, and cloud deployment."
                ),
                "key_competencies": ["Python & Asyncio", "FastAPI & Microservices", "LLM Orchestration & LangChain", "System Design & Latency Optimization"]
            },
            {
                "id": "fullstack-react-node",
                "name": "Senior Full Stack Engineer (React & Node)",
                "job_title": "Senior Full Stack Engineer",
                "job_description": (
                    "Responsibilities:\n"
                    "- Develop responsive modern web applications with React, TypeScript, and Tailwind CSS.\n"
                    "- Build high-throughput backend APIs with Node.js, Express, and PostgreSQL.\n"
                    "- Implement real-time WebSockets, WebRTC, and client-side audio/video processing.\n\n"
                    "Requirements:\n"
                    "- Strong proficiency in TypeScript, React, state management, and modern browser APIs.\n"
                    "- Experience building resilient REST & WebSocket backend services.\n"
                    "- Commitment to clean architecture, web performance, and accessible UI engineering."
                ),
                "key_competencies": ["React & TypeScript", "Node.js & Backend Architecture", "WebSockets & Real-time Web", "Frontend Performance"]
            },
            {
                "id": "devops-sre",
                "name": "Cloud DevOps & SRE Engineer",
                "job_title": "Cloud DevOps & SRE Engineer",
                "job_description": (
                    "Responsibilities:\n"
                    "- Architect and manage cloud infrastructure using Kubernetes, Docker, and Terraform.\n"
                    "- Build automated CI/CD deployment pipelines with zero-downtime rollouts.\n"
                    "- Maintain system observability, metrics, alerts (Prometheus/Grafana), and incident response.\n\n"
                    "Requirements:\n"
                    "- Strong expertise in Linux administration, Docker containers, and Kubernetes orchestration.\n"
                    "- Experience designing automated deployment pipelines and cloud infrastructure (AWS/GCP).\n"
                    "- Proven track record troubleshooting distributed production incidents."
                ),
                "key_competencies": ["Docker & Kubernetes", "CI/CD & Automation", "Observability & SRE", "Cloud Infrastructure"]
            },
            {
                "id": "product-manager",
                "name": "Technical Product Manager",
                "job_title": "Technical Product Manager",
                "job_description": (
                    "Responsibilities:\n"
                    "- Define product vision, technical roadmaps, and feature requirements for AI voice products.\n"
                    "- Collaborate closely with engineering, UX, and executive stakeholders to drive user outcomes.\n"
                    "- Conduct user research, define success metrics, and prioritize sprint backlogs.\n\n"
                    "Requirements:\n"
                    "- 3+ years experience as a technical product manager in software or AI products.\n"
                    "- Strong ability to bridge business objectives with technical engineering trade-offs.\n"
                    "- Excellent analytical reasoning and stakeholder management skills."
                ),
                "key_competencies": ["Product Strategy", "Technical Communication", "Feature Prioritization", "Stakeholder Management"]
            }
        ]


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

        job_description = payload.get("job_description")
        report = await evaluation_service.evaluate_interview(
            transcript=turns,
            session_id=session_id,
            candidate_name=candidate_name,
            job_role=job_role,
            job_description=job_description,
        )
        report_repository.save(report)
        return report.model_dump()


    @app.get("/api/livekit/token")
    async def get_token(
        room: str = Query(None, description="Room name"),
        identity: str = Query(None, description="Participant identity"),
    async def _generate_token_and_dispatch(
        room: str = None,
        identity: str = None,
        job_title: str = None,
        job_description: str = None,
        candidate_name: str = None,
    ):
        """Generate a participant access token for LiveKit WebRTC connection."""
        """Helper to create participant token, persist JD session, and dispatch agent with metadata."""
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

        from modules.livekit_agent.session_store import save_session_jd

        room_name = room or f"interview-{uuid.uuid4().hex[:8]}"
        participant_identity = identity or f"candidate-{uuid.uuid4().hex[:6]}"
        effective_candidate = candidate_name or "Candidate"
        effective_title = job_title or "Target Position"
        effective_jd = job_description or ""

        # Store JD details for this interview room
        save_session_jd(
            room_name=room_name,
            job_title=effective_title,
            job_description=effective_jd,
            candidate_name=effective_candidate,
        )

        token = (
            api.AccessToken(config.LIVEKIT_API_KEY, config.LIVEKIT_API_SECRET)
            .with_identity(participant_identity)
            .with_name("Candidate")
            .with_name(effective_candidate)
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
        # Explicitly dispatch agent with JD metadata
        try:
            lkapi = api.LiveKitAPI(
                url=config.LIVEKIT_URL,
                api_key=config.LIVEKIT_API_KEY,
                api_secret=config.LIVEKIT_API_SECRET,
            )
            try:
                metadata = json.dumps({
                    "job_title": effective_title,
                    "job_description": effective_jd,
                    "candidate_name": effective_candidate,
                }, ensure_ascii=False)

                dispatch = await lkapi.agent_dispatch.create_dispatch(
                    api.CreateAgentDispatchRequest(
                        agent_name=config.LIVEKIT_AGENT_NAME,
                        room=room_name,
                        metadata=metadata,
                    )
                )
                logger.info(
                    "Dispatched agent '%s' to room '%s' (dispatch ID: %s)",
                    "Dispatched agent '%s' to room '%s' for role '%s' (dispatch ID: %s)",
                    config.LIVEKIT_AGENT_NAME,
                    room_name,
                    effective_title,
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
            "job_title": effective_title,
            "candidate_name": effective_candidate,
        }


    @app.post("/api/livekit/token")
    async def create_token_post(payload: dict):
        """POST endpoint to generate token with full Job Description body."""
        return await _generate_token_and_dispatch(
            room=payload.get("room"),
            identity=payload.get("identity"),
            job_title=payload.get("job_title"),
            job_description=payload.get("job_description"),
            candidate_name=payload.get("candidate_name"),
        )


    @app.get("/api/livekit/token")
    async def get_token_query(
        room: str = Query(None, description="Room name"),
        identity: str = Query(None, description="Participant identity"),
        job_title: str = Query(None, description="Job title"),
        candidate_name: str = Query(None, description="Candidate name"),
    ):
        """GET endpoint for backward compatibility."""
        return await _generate_token_and_dispatch(
            room=room,
            identity=identity,
            job_title=job_title,
            candidate_name=candidate_name,
        )
else:
    app = None
