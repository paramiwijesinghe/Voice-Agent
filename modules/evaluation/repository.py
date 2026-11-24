"""Repository implementation for persisting Interview Evaluation Reports."""

import json
import logging
from pathlib import Path
from typing import Dict, List, Optional

from core.config import config
from domain.interfaces.evaluation import BaseReportRepository
from domain.models.evaluation import InterviewEvaluationReport

logger = logging.getLogger("evaluation-repository")


class JsonFileReportRepository(BaseReportRepository):
    """File-based repository storing evaluation reports as JSON in `config.REPORTS_DIR`."""

    def __init__(self, storage_dir: Optional[Path] = None):
        self.storage_dir = storage_dir or config.REPORTS_DIR
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self._memory_cache: Dict[str, InterviewEvaluationReport] = {}
        self._load_existing_reports()

    def _load_existing_reports(self) -> None:
        """Scan directory and load existing JSON reports into memory cache."""
        for file_path in self.storage_dir.glob("*.json"):
            try:
                data = json.loads(file_path.read_text(encoding="utf-8"))
                report = InterviewEvaluationReport.model_validate(data)
                self._memory_cache[report.session_id] = report
                self._memory_cache[report.id] = report
            except Exception as exc:
                logger.warning("Could not load report from %s: %s", file_path, exc)

    def save(self, report: InterviewEvaluationReport) -> None:
        """Save report to JSON file and update memory cache."""
        self._memory_cache[report.session_id] = report
        self._memory_cache[report.id] = report

        file_path = self.storage_dir / f"{report.session_id}.json"
        try:
            file_path.write_text(
                json.dumps(report.model_dump(), indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
            logger.info("Saved interview evaluation report to %s", file_path)
        except Exception as exc:
            logger.error("Failed to write report to %s: %s", file_path, exc)

    def get_by_id(self, report_id: str) -> Optional[InterviewEvaluationReport]:
        """Lookup report by its unique ID."""
        return self._memory_cache.get(report_id)

    def get_by_session_id(self, session_id: str) -> Optional[InterviewEvaluationReport]:
        """Lookup report by its interview room/session ID."""
        if session_id in self._memory_cache:
            return self._memory_cache[session_id]

        file_path = self.storage_dir / f"{session_id}.json"
        if file_path.exists():
            try:
                data = json.loads(file_path.read_text(encoding="utf-8"))
                report = InterviewEvaluationReport.model_validate(data)
                self._memory_cache[session_id] = report
                return report
            except Exception as exc:
                logger.error("Error reading report file %s: %s", file_path, exc)
        return None

    def list_all(self) -> List[InterviewEvaluationReport]:
        """List all unique evaluation reports sorted with newest first."""
        seen_ids = set()
        reports = []
        for report in self._memory_cache.values():
            if report.id not in seen_ids:
                seen_ids.add(report.id)
                reports.append(report)
        reports.sort(key=lambda r: r.interview_date, reverse=True)
        return reports


# Singleton instance
report_repository = JsonFileReportRepository()
