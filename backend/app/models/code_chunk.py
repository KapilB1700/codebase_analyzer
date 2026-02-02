"""Code chunk and web research cache models."""
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Integer, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from core.database import Base
from pgvector.sqlalchemy import Vector
import uuid


class CodeChunk(Base):
    """Code chunk with embeddings for semantic search."""
    __tablename__ = "code_chunks"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False, index=True)
    
    file_path = Column(String(500), nullable=False)
    chunk_type = Column(String(50), nullable=False)  # function, class, module, config
    chunk_content = Column(Text, nullable=False)
    start_line = Column(Integer, nullable=True)
    end_line = Column(Integer, nullable=True)
    
    # Metadata
    language = Column(String(50), nullable=True)
    function_name = Column(String(255), nullable=True)
    class_name = Column(String(255), nullable=True)
    
    # Embeddings (OpenAI ada-002 = 1536 dimensions)
    embedding = Column(Vector(1536), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    project = relationship("Project", back_populates="code_chunks")


class WebResearchCache(Base):
    """Cached web research results per project."""
    __tablename__ = "web_research_cache"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False, index=True)
    
    query = Column(String(500), nullable=False, index=True)
    results = Column(JSON, nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
