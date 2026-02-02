"""User schemas."""
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional
from datetime import datetime
from uuid import UUID
from app.models.user import UserRole

class UserBase(BaseModel):
    """Base user schema."""
    email: EmailStr
    full_name: Optional[str] = None

class UserCreate(UserBase):
    """User creation schema."""
    password: str = Field(..., min_length=8)

class UserUpdate(BaseModel):
    """User update schema."""
    full_name: Optional[str] = None
    password: Optional[str] = Field(None, min_length=8)
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None

class UserResponse(UserBase):
    """User response schema."""
    id: UUID
    role: UserRole
    is_active: bool
    created_at: datetime
    
    # Use Pydantic v2 ConfigDict
    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    """Token response schema."""
    access_token: str
    token_type: str = "bearer"
    role: Optional[str] = None  # Role is optional (included on login)

class TokenData(BaseModel):
    """Token data schema."""
    user_id: UUID
    email: str
    role: UserRole
