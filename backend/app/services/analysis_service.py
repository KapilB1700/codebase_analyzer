"""Analysis orchestration service."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.project import Project
from app.models.analysis import AnalysisState, AnalysisProgress, AgentOutput
from app.schemas.analysis import AnalysisStart
from typing import Optional, AsyncGenerator
from uuid import UUID
from datetime import datetime
import asyncio


class AnalysisService:
    """Analysis orchestration service."""
    
    @staticmethod
    async def get_analysis_state(db: AsyncSession, project_id: UUID) -> Optional[AnalysisState]:
        """Get analysis state."""
        result = await db.execute(
            select(AnalysisState).where(AnalysisState.project_id == project_id)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def start_analysis(
        db: AsyncSession,
        project_id: UUID,
        config: AnalysisStart
    ) -> Optional[AnalysisState]:
        """Start analysis."""
        analysis_state = await AnalysisService.get_analysis_state(db, project_id)
        if not analysis_state:
            return None
        
        analysis_state.status = "preprocessing"
        analysis_state.analysis_depth = config.analysis_depth
        analysis_state.verbosity = config.verbosity
        analysis_state.user_context = config.user_context
        analysis_state.started_at = datetime.utcnow()
        analysis_state.progress_percentage = 0.0
        
        await db.flush()
        await db.refresh(analysis_state)
        return analysis_state
    
    @staticmethod
    async def pause_analysis(db: AsyncSession, project_id: UUID) -> bool:
        """Pause analysis."""
        analysis_state = await AnalysisService.get_analysis_state(db, project_id)
        if not analysis_state:
            return False
        
        analysis_state.status = "paused"
        analysis_state.paused_at = datetime.utcnow()
        await db.flush()
        return True
    
    @staticmethod
    async def resume_analysis(db: AsyncSession, project_id: UUID) -> bool:
        """Resume analysis."""
        analysis_state = await AnalysisService.get_analysis_state(db, project_id)
        if not analysis_state or analysis_state.status != "paused":
            return False
        
        analysis_state.status = "analyzing"
        analysis_state.paused_at = None
        await db.flush()
        return True
    
    @staticmethod
    async def add_progress(
        db: AsyncSession,
        analysis_state_id: UUID,
        stage: str,
        message: str,
        level: str = "info"
    ):
        """Add progress entry."""
        progress = AnalysisProgress(
            analysis_state_id=analysis_state_id,
            stage=stage,
            message=message,
            level=level,
        )
        db.add(progress)
        await db.flush()
    
    @staticmethod
    async def update_progress_percentage(
        db: AsyncSession,
        analysis_state_id: UUID,
        percentage: float
    ):
        """Update progress percentage."""
        result = await db.execute(
            select(AnalysisState).where(AnalysisState.id == analysis_state_id)
        )
        analysis_state = result.scalar_one_or_none()
        if analysis_state:
            analysis_state.progress_percentage = percentage
            await db.flush()
    
    @staticmethod
    async def save_agent_output(
        db: AsyncSession,
        analysis_state_id: UUID,
        agent_name: str,
        output_data: dict,
        execution_time: Optional[float] = None,
        tokens_used: Optional[int] = None
    ):
        """Save agent output."""
        agent_output = AgentOutput(
            analysis_state_id=analysis_state_id,
            agent_name=agent_name,
            output_data=output_data,
            execution_time_seconds=execution_time,
            tokens_used=tokens_used,
        )
        db.add(agent_output)
        await db.flush()
    
    @staticmethod
    async def inject_context(
        db: AsyncSession,
        project_id: UUID,
        context: str
    ) -> bool:
        """Inject user context."""
        analysis_state = await AnalysisService.get_analysis_state(db, project_id)
        if not analysis_state:
            return False
        
        if analysis_state.user_context:
            analysis_state.user_context += f"\n\n---\n\n{context}"
        else:
            analysis_state.user_context = context
        
        await db.flush()
        return True
