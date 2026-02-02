"""Project model."""
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Enum as SQLEnum, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from core.database import Base
import uuid
import enum


class ProjectSource(str, enum.Enum):
    """Project source type."""
    ZIP_UPLOAD = "zip_upload"
    GITHUB_URL = "github_url"


class PersonaType(str, enum.Enum):
    """Persona type for analysis."""
    SDE = "sde"
    PM = "pm"
    BOTH = "both"


class Project(Base):
    """Project model."""
    __tablename__ = "projects"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    source_type = Column(SQLEnum(ProjectSource), nullable=False)
    source_path = Column(String(500), nullable=True)  # Local path for ZIP
    github_url = Column(String(500), nullable=True)
    persona = Column(SQLEnum(PersonaType), default=PersonaType.BOTH, nullable=False)
    
    # Metadata
    language = Column(String(50), nullable=True)
    framework = Column(String(100), nullable=True)
    entry_points = Column(JSON, default=list, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    analysis_state = relationship("AnalysisState", back_populates="project", uselist=False)
    code_chunks = relationship("CodeChunk", back_populates="project", cascade="all, delete-orphan")
