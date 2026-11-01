"""Domain models for conversation and voice agents."""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class Message(BaseModel):
    """Chat message representation."""
    role: str = Field(..., description="Role of the speaker: user, assistant, system")
    content: str = Field(..., description="Text content of the message")


class AgentState(BaseModel):
    """Runtime state representation."""
    is_active: bool = True
    session_id: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

