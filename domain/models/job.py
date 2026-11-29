"""Domain models for Job Description and Interview Setup."""

from typing import List, Optional
from pydantic import BaseModel, Field


class JobSetupRequest(BaseModel):
    """Configuration provided by recruiter before launching an interview."""
    job_title: str = Field(..., description="Job title for the position (e.g. 'Senior Python & AI Engineer')")
    job_description: str = Field(..., description="Full job description, responsibilities, and required competencies")
    candidate_name: Optional[str] = Field(default="Candidate", description="Name of the candidate being interviewed")
    seniority_level: Optional[str] = Field(default="Mid-Senior", description="Seniority level (e.g. Junior, Mid, Senior, Lead)")
    key_competencies: Optional[List[str]] = Field(default_factory=list, description="Specific skills to test")


class JobTemplate(BaseModel):
    """Pre-configured Job Description template for quick recruiter selection."""
    id: str
    name: str
    job_title: str
    job_description: str
    key_competencies: List[str]
