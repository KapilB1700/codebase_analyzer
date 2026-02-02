"""Admin-only routes."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from core.database import get_db
from app.models.user import User, UserRole
from app.dependencies import get_current_admin
from app.utils.errors import UserFriendlyError, raise_error, not_found_error
from pydantic import BaseModel
from typing import List
from datetime import datetime
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/admin", tags=["Admin"])

class UserListResponse(BaseModel):
    id: str
    email: str
    full_name: str
    role: str
    is_active: bool
    created_at: str

class UpdateUserRoleRequest(BaseModel):
    role: str

@router.get("/users", response_model=List[UserListResponse])
async def list_all_users(
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """List all users (admin only)."""
    try:
        result = await db.execute(select(User).order_by(User.created_at.desc()))
        users = result.scalars().all()
        
        return [
            UserListResponse(
                id=str(user.id),
                email=user.email,
                full_name=user.full_name or "",
                role=user.role.value,
                is_active=user.is_active,
                created_at=user.created_at.isoformat() if user.created_at else datetime.now().isoformat()
            )
            for user in users
        ]
        
    except Exception as e:
        logger.error(f"List users error: {e}")
        raise_error(UserFriendlyError.DATABASE_ERROR, status.HTTP_500_INTERNAL_SERVER_ERROR)

@router.patch("/users/{user_id}/role")
async def update_user_role(
    user_id: str,
    role_data: UpdateUserRoleRequest,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """Update user role (admin only)."""
    try:
        if role_data.role not in ["user", "admin"]:
            raise_error("Invalid role. Please select either 'User' or 'Admin'.")
        
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        
        if not user:
            not_found_error("User not found.")
        
        if str(user.id) == str(current_admin.id):
            raise_error("You cannot change your own role.")
        
        user.role = UserRole.ADMIN if role_data.role == "admin" else UserRole.USER
        await db.commit()
        
        return {"message": f"User role successfully updated to {role_data.role.title()}."}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Update role error: {e}")
        await db.rollback()
        raise_error(UserFriendlyError.SOMETHING_WENT_WRONG, status.HTTP_500_INTERNAL_SERVER_ERROR)

@router.patch("/users/{user_id}/toggle-active")
async def toggle_user_active(
    user_id: str,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db)
):
    """Activate/deactivate user (admin only)."""
    try:
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalar_one_or_none()
        
        if not user:
            not_found_error("User not found.")
        
        if str(user.id) == str(current_admin.id):
            raise_error("You cannot deactivate your own account.")
        
        user.is_active = not user.is_active
        await db.commit()
        
        status_msg = "activated" if user.is_active else "deactivated"
        return {
            "message": f"User account successfully {status_msg}.",
            "is_active": user.is_active
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Toggle active error: {e}")
        await db.rollback()
        raise_error(UserFriendlyError.SOMETHING_WENT_WRONG, status.HTTP_500_INTERNAL_SERVER_ERROR)
