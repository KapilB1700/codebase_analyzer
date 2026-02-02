"""Analysis schemas."""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID


class AnalysisStart(BaseModel):
    """Start analysis schema."""
    analysis_depth: str = Field(default="standard", pattern="^(basic|standard|deep)$")
    verbosity: str = Field(default="normal", pattern="^(concise|normal|detailed)$")
    user_context: Optional[str] = None


class AnalysisStateResponse(BaseModel):
    """Analysis state response schema."""
    id: UUID
    project_id: UUID
    status: str
    current_stage: Optional[str]
    progress_percentage: float
    analysis_depth: str
    verbosity: str
    user_context: Optional[str]
    started_at: Optional[datetime]
    paused_at: Optional[datetime]
    completed_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class ProgressEntry(BaseModel):
    """Progress entry schema."""
    timestamp: datetime
    stage: str
    message: str
    level: str
    
    class Config:
        from_attributes = True


class AgentOutputResponse(BaseModel):
    """Agent output response schema."""
    agent_name: str
    output_data: Dict[str, Any]
    execution_time_seconds: Optional[float]
    tokens_used: Optional[int]
    created_at: datetime
    
    class Config:
        from_attributes = True


class QuestionRequest(BaseModel):
    """Question request schema."""
    question: str = Field(..., min_length=1)


class QuestionResponse(BaseModel):
    """Question response schema."""
    answer: str
    citations: List[Dict[str, Any]]


class ContextInjection(BaseModel):
    """Context injection schema."""
    context: str = Field(..., min_length=1)


class DocumentationResponse(BaseModel):
    """Documentation response schema."""
    persona: str
    content: str
    diagrams: List[Dict[str, Any]]
