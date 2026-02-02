"""Project routes."""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from core.database import get_db
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse
from app.services.project_service import ProjectService
from app.dependencies import get_current_user
from app.models.user import User, UserRole
from app.models.project import ProjectSource, PersonaType
from app.utils.errors import UserFriendlyError, raise_error, not_found_error, permission_error
from typing import List
from uuid import UUID
import os
import aiofiles
import logging
from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()
router = APIRouter(prefix="/projects", tags=["Projects"])

@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
async def create_project(
    name: str = Form(...),
    description: str = Form(None),
    source_type: ProjectSource = Form(...),
    persona: PersonaType = Form(PersonaType.BOTH),
    github_url: str = Form(None),
    file: UploadFile = File(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create new project."""
    try:
        # Validate project name
        if not name or len(name.strip()) == 0:
            raise_error(UserFriendlyError.PROJECT_NAME_REQUIRED)
        
        if len(name) > 255:
            raise_error(UserFriendlyError.PROJECT_NAME_TOO_LONG)
        
        # Validate based on source type
        if source_type == ProjectSource.ZIP_UPLOAD:
            if not file:
                raise_error(UserFriendlyError.FILE_REQUIRED)
            
            # Check file type
            if not file.filename.endswith('.zip'):
                raise_error(UserFriendlyError.INVALID_FILE_TYPE)
        
        if source_type == ProjectSource.GITHUB_URL:
            if not github_url:
                raise_error(UserFriendlyError.GITHUB_URL_REQUIRED)
            
            # Validate GitHub URL format
            if not github_url.startswith('https://github.com/'):
                raise_error(UserFriendlyError.INVALID_GITHUB_URL)
        
        # Handle file upload
        file_path = None
        if file:
            try:
                os.makedirs(settings.upload_dir, exist_ok=True)
                file_path = os.path.join(settings.upload_dir, f"{current_user.id}_{file.filename}")
                
                async with aiofiles.open(file_path, 'wb') as f:
                    content = await file.read()
                    
                    # Check file size (100MB limit)
                    if len(content) > 100 * 1024 * 1024:
                        raise_error(UserFriendlyError.FILE_TOO_LARGE)
                    
                    await f.write(content)
            except Exception as e:
                logger.error(f"File upload error: {e}")
                if file_path and os.path.exists(file_path):
                    os.remove(file_path)
                raise_error("Failed to upload file. Please try again.")
        
        # Create project
        project_data = ProjectCreate(
            name=name,
            description=description,
            source_type=source_type,
            github_url=github_url,
            persona=persona
        )
        
        project, error = await ProjectService.create_project(db, current_user.id, project_data, file_path)
        
        if error:
            # Clean up uploaded file
            if file_path and os.path.exists(file_path):
                os.remove(file_path)
            
            # Map technical errors to user-friendly messages
            if "zip" in error.lower():
                raise_error(UserFriendlyError.INVALID_ZIP_FILE)
            elif "code" in error.lower() or "source" in error.lower():
                raise_error(UserFriendlyError.NO_CODE_FILES)
            elif "empty" in error.lower():
                raise_error(UserFriendlyError.EMPTY_REPOSITORY)
            elif "github" in error.lower():
                raise_error(UserFriendlyError.INVALID_GITHUB_URL)
            else:
                raise_error(f"Project creation failed: {error}")
        
        await db.commit()
        return project
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Create project error: {e}")
        await db.rollback()
        raise_error(UserFriendlyError.SOMETHING_WENT_WRONG, status.HTTP_500_INTERNAL_SERVER_ERROR)

@router.get("", response_model=List[ProjectResponse])
async def list_projects(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    List projects.
    
    - **Admin users**: See ALL projects from all users
    - **Regular users**: See only their own projects
    """
    try:
        if current_user.role == UserRole.ADMIN:
            projects = await ProjectService.list_all_projects(db, skip, limit)
        else:
            projects = await ProjectService.list_projects(db, current_user.id, skip, limit)
        
        return projects
        
    except Exception as e:
        logger.error(f"List projects error: {e}")
        raise_error(UserFriendlyError.DATABASE_ERROR, status.HTTP_500_INTERNAL_SERVER_ERROR)

@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get project details.
    
    - **Admin users**: Can view any project
    - **Regular users**: Can only view their own projects
    """
    try:
        if current_user.role == UserRole.ADMIN:
            project = await ProjectService.get_project_admin(db, project_id)
        else:
            project = await ProjectService.get_project(db, project_id, current_user.id)
        
        if not project:
            not_found_error(UserFriendlyError.PROJECT_NOT_FOUND)
        
        return project
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get project error: {e}")
        raise_error(UserFriendlyError.DATABASE_ERROR, status.HTTP_500_INTERNAL_SERVER_ERROR)

@router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: UUID,
    project_data: ProjectUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update project.
    
    - **Admin users**: Can update any project
    - **Regular users**: Can only update their own projects
    """
    try:
        # Validate inputs
        if project_data.name and len(project_data.name) > 255:
            raise_error(UserFriendlyError.PROJECT_NAME_TOO_LONG)
        
        if current_user.role == UserRole.ADMIN:
            existing_project = await ProjectService.get_project_admin(db, project_id)
            if not existing_project:
                not_found_error(UserFriendlyError.PROJECT_NOT_FOUND)
            
            if project_data.name:
                existing_project.name = project_data.name
            if project_data.description is not None:
                existing_project.description = project_data.description
            if project_data.persona:
                existing_project.persona = project_data.persona
            
            await db.flush()
            await db.refresh(existing_project)
            project = existing_project
        else:
            project = await ProjectService.update_project(db, project_id, current_user.id, project_data)
            if not project:
                not_found_error(UserFriendlyError.PROJECT_NOT_FOUND)
        
        await db.commit()
        return project
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Update project error: {e}")
        await db.rollback()
        raise_error(UserFriendlyError.SOMETHING_WENT_WRONG, status.HTTP_500_INTERNAL_SERVER_ERROR)

@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete project.
    
    - **Admin users**: Can delete any project
    - **Regular users**: Can only delete their own projects
    """
    try:
        if current_user.role == UserRole.ADMIN:
            project = await ProjectService.get_project_admin(db, project_id)
            if not project:
                not_found_error(UserFriendlyError.PROJECT_NOT_FOUND)
            
            from app.utils.file_utils import cleanup_directory
            if project.source_path:
                cleanup_directory(project.source_path)
            
            await db.delete(project)
            await db.commit()
        else:
            success = await ProjectService.delete_project(db, project_id, current_user.id)
            if not success:
                not_found_error(UserFriendlyError.PROJECT_NOT_FOUND)
            await db.commit()
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete project error: {e}")
        await db.rollback()
        raise_error(UserFriendlyError.SOMETHING_WENT_WRONG, status.HTTP_500_INTERNAL_SERVER_ERROR)
