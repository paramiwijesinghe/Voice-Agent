"""Web server entrypoint proxy.

Re-exports FastAPI application from `modules.basic_agent.server`
to maintain complete backward compatibility with existing Docker and uvicorn commands.
"""

from modules.basic_agent.server import app

__all__ = ["app"]
