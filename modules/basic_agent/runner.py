"""Basic voice agent runner implementation."""

import logging
from typing import Any

from core.config import config
from domain.interfaces.agent_runner import BaseAgentRunner

logger = logging.getLogger("basic-agent-runner")


class BasicAgentRunner(BaseAgentRunner):
    """Runner for the Basic Voice Agent FastAPI server."""

    def run(self, *args: Any, **kwargs: Any) -> None:
        """Run the Basic Agent via uvicorn web server."""
        try:
            import uvicorn
        except ImportError as exc:
            raise ImportError(
                "The 'uvicorn' package is required to run the Basic Voice Agent server. "
                "Please install dependencies with: pip install -r requirements.txt"
            ) from exc

        config.validate()
        logger.info(
            "Starting Basic Voice Agent on %s:%d (mode: %s)...",
            config.SERVER_HOST,
            config.SERVER_PORT,
            config.AGENT_MODE.value,
        )
        uvicorn.run(
            "modules.basic_agent.server:app",
            host=config.SERVER_HOST,
            port=config.SERVER_PORT,
            reload=False,
            log_level=config.LOG_LEVEL.lower(),
        )
