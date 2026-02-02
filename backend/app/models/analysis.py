"""Analysis state and progress models."""

from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Integer, Boolean, JSON, Float, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from core.database import Base
import uuid
import enum


class AnalysisStatus(str, enum.Enum):
    """Analysis status."""
    PENDING = "pending"
    PREPROCESSING = "preprocessing"
    ANALYZING = "analyzing"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"


class AnalysisState(Base):
    """Analysis state model for pause/resume."""
    __tablename__ = "analysis_states"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), unique=True, nullable=False, index=True)
    status = Column(String(50), default=AnalysisStatus.PENDING.value, nullable=False)
    current_stage = Column(String(100), nullable=True)
    progress_percentage = Column(Float, default=0.0, nullable=False)
    
    # LangGraph state
    langgraph_state = Column(JSON, default=dict, nullable=True)
    last_completed_node = Column(String(100), nullable=True)
    
    # Configuration
    analysis_depth = Column(String(20), default="standard", nullable=False)  # basic, standard, deep
    verbosity = Column(String(20), default="normal", nullable=False)  # concise, normal, detailed
    
    # User context
    user_context = Column(Text, nullable=True)
    
    # Timestamps
    started_at = Column(DateTime(timezone=True), nullable=True)
    paused_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    project = relationship("Project", back_populates="analysis_state")
    progress_entries = relationship("AnalysisProgress", back_populates="analysis_state", cascade="all, delete-orphan")
    agent_outputs = relationship("AgentOutput", back_populates="analysis_state", cascade="all, delete-orphan")


class AnalysisProgress(Base):
    """Analysis progress log entries."""
    __tablename__ = "analysis_progress"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    analysis_state_id = Column(UUID(as_uuid=True), ForeignKey("analysis_states.id"), nullable=False, index=True)
    
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    stage = Column(String(100), nullable=False)
    message = Column(Text, nullable=False)
    level = Column(String(20), default="info", nullable=False)  # info, warning, error, success
    
    # Relationships
    analysis_state = relationship("AnalysisState", back_populates="progress_entries")


class AgentOutput(Base):
    """Agent output storage."""
    __tablename__ = "agent_outputs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    analysis_state_id = Column(UUID(as_uuid=True), ForeignKey("analysis_states.id"), nullable=False, index=True)
    
    agent_name = Column(String(100), nullable=False, index=True)
    output_data = Column(JSON, nullable=False)
    execution_time_seconds = Column(Float, nullable=True)
    tokens_used = Column(Integer, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    analysis_state = relationship("AnalysisState", back_populates="agent_outputs")
    
    # ✅ ADDED: Prevent duplicate agent outputs for same analysis
    __table_args__ = (
        UniqueConstraint('analysis_state_id', 'agent_name', name='uq_analysis_state_agent'),
    )