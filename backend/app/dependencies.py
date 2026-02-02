"""Dependencies for route protection."""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from jose import JWTError, jwt, ExpiredSignatureError
from core.database import get_db
from app.models.user import User, UserRole
from app.services.auth_service import AuthService
from app.utils.errors import UserFriendlyError, auth_error, permission_error
from app.config import settings

security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Get current authenticated user."""
    token = credentials.credentials
    
    try:
        payload = jwt.decode(
            token, 
            settings.secret_key,
            algorithms=[settings.algorithm]
        )
        user_id: str = payload.get("sub")
        if user_id is None:
            auth_error(UserFriendlyError.TOKEN_INVALID)
            
    except ExpiredSignatureError:
        auth_error(UserFriendlyError.TOKEN_EXPIRED)
    except JWTError:
        auth_error(UserFriendlyError.TOKEN_INVALID)
    
    user = await AuthService.get_user_by_id(db, user_id)
    if user is None:
        auth_error(UserFriendlyError.TOKEN_INVALID)
    
    if not user.is_active:
        auth_error(UserFriendlyError.ACCOUNT_INACTIVE)
    
    return user

async def get_current_admin(
    current_user: User = Depends(get_current_user)
) -> User:
    """Verify current user is admin."""
    if current_user.role != UserRole.ADMIN:
        permission_error(UserFriendlyError.ADMIN_REQUIRED)
    return current_user
