"""User entity for restaurant booking system"""

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, ConfigDict
from enum import Enum


class UserRole(str, Enum):
    CUSTOMER = "customer"
    ADMIN = "admin"
    MANAGER = "manager"


class User(BaseModel):
    """User entity representing a customer or staff member"""
    
    id: Optional[int] = None
    email: EmailStr
    password_hash: str
    full_name: str
    phone_number: Optional[str] = None
    role: UserRole = UserRole.CUSTOMER
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    # ✅ Pydantic v2 config
    model_config = ConfigDict(
        from_attributes=True,
        protected_namespaces=()  # разрешает любые поля, включая model_*
    )


class UserCreate(BaseModel):
    """User creation DTO"""
    email: EmailStr
    password: str
    full_name: str
    phone_number: Optional[str] = None
    role: UserRole = UserRole.CUSTOMER


class UserUpdate(BaseModel):
    """User update DTO"""
    full_name: Optional[str] = None
    phone_number: Optional[str] = None
    is_active: Optional[bool] = None


class UserLogin(BaseModel):
    """User login DTO"""
    email: EmailStr
    password: str
