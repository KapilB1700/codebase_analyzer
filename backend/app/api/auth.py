"""Authentication routes."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from core.database import get_db
from app.schemas.user import UserCreate, UserResponse, Token
from app.services.auth_service import AuthService
from app.utils.errors import UserFriendlyError, raise_error, auth_error
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["Authentication"])

class LoginRequest(BaseModel):
    """Login request."""
    email: str
    password: str

@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def signup(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """Register new user."""
    try:
        # Check if user exists
        existing_user = await AuthService.get_user_by_email(db, user_data.email)
        if existing_user:
            raise_error(UserFriendlyError.EMAIL_ALREADY_EXISTS, status.HTTP_409_CONFLICT)
        
        # Validate password strength
        if len(user_data.password) < 8:
            raise_error(UserFriendlyError.WEAK_PASSWORD)
        
        # Create user
        user = await AuthService.create_user(db, user_data)
        await db.commit()
        await db.refresh(user)
        
        return UserResponse.model_validate(user)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Signup error: {e}")
        await db.rollback()
        raise_error(UserFriendlyError.SOMETHING_WENT_WRONG, status.HTTP_500_INTERNAL_SERVER_ERROR)

@router.post("/login", response_model=Token)
async def login(
    login_data: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """Login user."""
    try:
        user = await AuthService.authenticate_user(db, login_data.email, login_data.password)
        
        if not user:
            auth_error(UserFriendlyError.INVALID_CREDENTIALS)
        
        if not user.is_active:
            auth_error(UserFriendlyError.ACCOUNT_INACTIVE)
        
        token = AuthService.create_token(user)
        return token
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise_error(UserFriendlyError.SOMETHING_WENT_WRONG, status.HTTP_500_INTERNAL_SERVER_ERROR)
