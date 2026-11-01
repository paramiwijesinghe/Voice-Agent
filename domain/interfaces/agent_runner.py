"""Abstract interface for agent execution runners."""

from abc import ABC, abstractmethod
from typing import Any


class BaseAgentRunner(ABC):
    """Abstract base class representing an agent runner."""

    @abstractmethod
    def run(self, *args: Any, **kwargs: Any) -> None:
        """Start and run the agent."""
        pass

