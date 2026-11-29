"""Session metadata store for Job Descriptions and candidate info.

Provides safe storage and lookup of JD details associated with interview rooms.
"""

import json
import logging
from typing import Any, Dict, Optional
from core.config import config

logger = logging.getLogger("session-store")

# In-memory session metadata mapping: room_name -> metadata dict
_SESSION_STORE: Dict[str, Dict[str, Any]] = {}
_STORE_FILE = config.REPORTS_DIR / ".session_meta.json"


def _load_store():
    global _SESSION_STORE
    if _STORE_FILE.exists():
        try:
            _SESSION_STORE = json.loads(_STORE_FILE.read_text(encoding="utf-8"))
        except Exception as exc:
            logger.debug("Could not load session store file: %s", exc)


def _save_store():
    try:
        _STORE_FILE.write_text(json.dumps(_SESSION_STORE, ensure_ascii=False), encoding="utf-8")
    except Exception as exc:
        logger.debug("Could not save session store file: %s", exc)


_load_store()


def save_session_jd(
    room_name: str,
    job_title: str,
    job_description: str,
    candidate_name: Optional[str] = "Candidate",
    extra: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Store Job Description and Candidate details for a given room."""
    data = {
        "job_title": job_title,
        "job_description": job_description,
        "candidate_name": candidate_name or "Candidate",
        **(extra or {}),
    }
    _SESSION_STORE[room_name] = data
    _save_store()
    logger.info("Saved JD for room '%s' (Job Title: '%s', Candidate: '%s')", room_name, job_title, candidate_name)
    return data


def get_session_jd(room_name: str) -> Optional[Dict[str, Any]]:
    """Retrieve stored JD and candidate info for a room."""
    if room_name not in _SESSION_STORE:
        _load_store()
    return _SESSION_STORE.get(room_name)
