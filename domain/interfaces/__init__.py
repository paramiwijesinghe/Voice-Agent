"""Domain interfaces."""

from domain.interfaces.agent_runner import BaseAgentRunner
from domain.interfaces.evaluation import BaseEvaluationService, BaseReportRepository

__all__ = ["BaseAgentRunner", "BaseEvaluationService", "BaseReportRepository"]
