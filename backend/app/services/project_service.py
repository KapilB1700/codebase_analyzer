"""Project service."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.project import Project, ProjectSource
from app.models.analysis import AnalysisState
from app.schemas.project import ProjectCreate, ProjectUpdate
from typing import Optional, List
from uuid import UUID
import os
from pathlib import Path
from app.utils.file_utils import validate_zip_file, extract_zip, clone_github_repo, check_repository_validity, cleanup_directory
from app.utils.validation import validate_github_url
from app.config import get_settings

settings = get_settings()


class ProjectService:
    """Project service."""
    
    @staticmethod
    async def create_project(
        db: AsyncSession,
        user_id: UUID,
        project_data: ProjectCreate,
        file_path: Optional[str] = None
    ) -> tuple[Optional[Project], Optional[str]]:
        """Create new project."""
        # Validate based on source type
        if project_data.source_type == ProjectSource.ZIP_UPLOAD:
            if not file_path:
                return None, "ZIP file is required for ZIP upload projects"
            
            is_valid, error = validate_zip_file(file_path)
            if not is_valid:
                return None, error
            
            # Extract ZIP
            extract_dir = os.path.join(settings.upload_dir, f"project_{user_id}")
            os.makedirs(extract_dir, exist_ok=True)
            
            success, error = extract_zip(file_path, extract_dir)
            if not success:
                cleanup_directory(extract_dir)
                return None, error
            
            # Validate repository
            is_valid, error = check_repository_validity(extract_dir)
            if not is_valid:
                cleanup_directory(extract_dir)
                return None, error
            
            source_path = extract_dir
            github_url = None
            
        elif project_data.source_type == ProjectSource.GITHUB_URL:
            if not project_data.github_url:
                return None, "GitHub URL is required for GitHub projects"
            
            is_valid, error = validate_github_url(str(project_data.github_url))
            if not is_valid:
                return None, error
            
            # Clone repository
            clone_dir, error = clone_github_repo(str(project_data.github_url))
            if error:
                return None, error
            
            # Validate repository
            is_valid, error = check_repository_validity(clone_dir)
            if not is_valid:
                cleanup_directory(clone_dir)
                return None, error
            
            source_path = clone_dir
            github_url = str(project_data.github_url)
        else:
            return None, "Invalid source type"
        
        # Create project
        project = Project(
            user_id=user_id,
            name=project_data.name,
            description=project_data.description,
            source_type=project_data.source_type,
            source_path=source_path,
            github_url=github_url,
            persona=project_data.persona,
        )
        db.add(project)
        await db.flush()
        
        # Create analysis state
        analysis_state = AnalysisState(
            project_id=project.id,
            status="pending",
        )
        db.add(analysis_state)
        await db.flush()
        
        await db.refresh(project)
        return project, None
    
    @staticmethod
    async def get_project(db: AsyncSession, project_id: UUID, user_id: UUID) -> Optional[Project]:
        """Get project by ID."""
        result = await db.execute(
            select(Project).where(
                Project.id == project_id,
                Project.user_id == user_id
            )
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_project_admin(db: AsyncSession, project_id: UUID) -> Optional[Project]:
        """Get project by ID (admin)."""
        result = await db.execute(select(Project).where(Project.id == project_id))
        return result.scalar_one_or_none()
    
    @staticmethod
    async def list_projects(db: AsyncSession, user_id: UUID, skip: int = 0, limit: int = 100) -> List[Project]:
        """List user projects."""
        result = await db.execute(
            select(Project)
            .where(Project.user_id == user_id)
            .order_by(Project.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    @staticmethod
    async def list_all_projects(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Project]:
        """List all projects (admin)."""
        result = await db.execute(
            select(Project)
            .order_by(Project.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    @staticmethod
    async def update_project(
        db: AsyncSession,
        project_id: UUID,
        user_id: UUID,
        project_data: ProjectUpdate
    ) -> Optional[Project]:
        """Update project."""
        project = await ProjectService.get_project(db, project_id, user_id)
        if not project:
            return None
        
        if project_data.name:
            project.name = project_data.name
        if project_data.description is not None:
            project.description = project_data.description
        if project_data.persona:
            project.persona = project_data.persona
        
        await db.flush()
        await db.refresh(project)
        return project
    
    @staticmethod
    async def delete_project(db: AsyncSession, project_id: UUID, user_id: UUID) -> bool:
        """Delete project."""
        project = await ProjectService.get_project(db, project_id, user_id)
        if not project:
            return False
        
        # Cleanup files
        if project.source_path:
            cleanup_directory(project.source_path)
        
        await db.delete(project)
        await db.flush()
        return True
