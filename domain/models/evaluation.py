"""Domain models for Interview Evaluation Report."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class TranscriptTurn(BaseModel):
    """A single turn in the interview conversation."""
    role: str = Field(..., description="Speaker role: 'assistant', 'user', or 'system'")
    content: str = Field(..., description="Spoken or transcribed dialogue")
    timestamp: Optional[str] = Field(default_factory=lambda: datetime.utcnow().isoformat())


class ScoreCategory(BaseModel):
    """Categorical assessment score."""
    name: str = Field(..., description="Category name (e.g. Role Knowledge, Scenario Thinking)")
    score: int = Field(..., ge=0, le=100, description="Score from 0 to 100")
    rating: str = Field(..., description="Rating label: 'Excellent', 'Good', 'Needs Improvement', 'Unsatisfactory'")
    feedback: str = Field(..., description="Detailed feedback on this competency")


class EvaluationEvidence(BaseModel):
    """Evidence linked to a specific interview question and answer."""
    question: str = Field(..., description="Question asked during the interview")
    candidate_answer: str = Field(..., description="Summary or excerpt of the candidate's answer")
    score: int = Field(..., ge=0, le=100, description="Score for this specific response (0-100)")
    assessment: str = Field(..., description="Assessment of the answer quality and accuracy")
    observed_strengths: List[str] = Field(default_factory=list, description="Strengths identified in this response")
    observed_weaknesses: List[str] = Field(default_factory=list, description="Weaknesses or gaps identified")


class InterviewEvaluationReport(BaseModel):
    """Complete Interview Evaluation Report for recruiters and hiring managers."""
    id: str = Field(..., description="Unique report identifier")
    session_id: str = Field(..., description="Associated interview room or session ID")
    candidate_name: str = Field(default="Candidate", description="Name of the candidate")
    job_role: str = Field(default="General Interview", description="Job position or category assessed")
    job_description: Optional[str] = Field(default=None, description="Target Job Description evaluated against")
    interview_date: str = Field(default_factory=lambda: datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC"))
    
    # Core Evaluation Metrics
    overall_score: int = Field(..., ge=0, le=100, description="Overall interview score (0-100)")
    recommendation: str = Field(
        ...,
        description="Hiring recommendation: 'Strong Hire', 'Hire', 'Leaning Hire', or 'Do Not Hire'",
    )
    executive_summary: str = Field(
        ...,
        description="Concise executive summary of candidate suitability for the role",
    )

    # Detailed Breakdown
    category_scores: List[ScoreCategory] = Field(
        default_factory=list,
        description="Scores across core assessment dimensions",
    )
    evidence: List[EvaluationEvidence] = Field(
        default_factory=list,
        description="Evidence and Q&A breakdown from the interview",
    )
    strengths: List[str] = Field(
        default_factory=list,
        description="Key strengths demonstrated during the interview",
    )
    weaknesses: List[str] = Field(
        default_factory=list,
        description="Areas needing improvement or skill gaps",
    )
    recruiter_recommendations: List[str] = Field(
        default_factory=list,
        description="Actionable next steps and recommendations for the hiring team",
    )
