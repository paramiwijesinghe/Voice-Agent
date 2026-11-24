"""Domain interfaces for evaluation services and report repositories."""

from abc import ABC, abstractmethod
from typing import List, Optional
from domain.models.evaluation import InterviewEvaluationReport, TranscriptTurn


class BaseEvaluationService(ABC):
    """Abstract service interface for generating interview evaluation reports."""

    @abstractmethod
    async def evaluate_interview(
        self,
        transcript: List[TranscriptTurn],
        session_id: str,
        job_role: Optional[str] = None,
        candidate_name: Optional[str] = None,
    ) -> InterviewEvaluationReport:
        """Evaluate a full interview transcript and generate an evaluation report."""
        pass


class BaseReportRepository(ABC):
    """Abstract repository for persisting and retrieving evaluation reports."""

    @abstractmethod
    def save(self, report: InterviewEvaluationReport) -> None:
        """Save an evaluation report."""
        pass

    @abstractmethod
    def get_by_id(self, report_id: str) -> Optional[InterviewEvaluationReport]:
        """Retrieve a report by its unique ID."""
        pass

    @abstractmethod
    def get_by_session_id(self, session_id: str) -> Optional[InterviewEvaluationReport]:
        """Retrieve a report by its session/room ID."""
        pass

    @abstractmethod
    def list_all(self) -> List[InterviewEvaluationReport]:
        """List all saved evaluation reports."""
        pass
