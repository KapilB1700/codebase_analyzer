"""Project schemas."""
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List
from datetime import datetime
from uuid import UUID
from app.models.project import ProjectSource, PersonaType


class ProjectCreate(BaseModel):
    """Project creation schema."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    source_type: ProjectSource
    github_url: Optional[HttpUrl] = None
    persona: PersonaType = PersonaType.BOTH


class ProjectUpdate(BaseModel):
    """Project update schema."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    persona: Optional[PersonaType] = None


class ProjectResponse(BaseModel):
    """Project response schema."""
    id: UUID
    user_id: UUID
    name: str
    description: Optional[str]
    source_type: ProjectSource
    source_path: Optional[str]
    github_url: Optional[str]
    persona: PersonaType
    language: Optional[str]
    framework: Optional[str]
    entry_points: Optional[List[str]]
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True
