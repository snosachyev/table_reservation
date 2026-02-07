"""Authentication DTOs"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, ConfigDict


class LoginRequest(BaseModel):
    """Login request DTO"""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """User response DTO"""
    id: Optional[int] = None
    email: EmailStr
    full_name: str
    phone_number: Optional[str] = None
    role: str
    is_active: bool
    created_at: Optional[datetime] = None

    # ✅ Pydantic v2 config
    model_config = ConfigDict(
        from_attributes=True,
        protected_namespaces=()  # разрешает любые поля, включая model_*
    )


class LoginResponse(BaseModel):
    """Login response DTO"""
    access_token: str
    token_type: str
    user: UserResponse


class RegisterRequest(BaseModel):
    """User registration request DTO"""
    email: EmailStr
    password: str
    full_name: str
    phone_number: Optional[str] = None


# ✅ Forward reference resolution (уже v2 стиль)
LoginResponse.model_rebuild()
