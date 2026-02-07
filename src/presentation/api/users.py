"""Users API endpoints"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ...infrastructure.database.session import get_db
from ...application.dto.auth import UserResponse
from ...domain.repositories.user_repository import UserRepository
from ...infrastructure.repositories.user_repository import SQLAlchemyUserRepository
from .auth import get_current_user, UserResponse as AuthUserResponse

router = APIRouter()

def get_user_repository(db: Session = Depends(get_db)) -> UserRepository:
    """Get user repository instance"""
    return SQLAlchemyUserRepository(db)

@router.get("/", response_model=List[UserResponse])
async def get_users(
    skip: int = 0,
    limit: int = 100,
    current_user: AuthUserResponse = Depends(get_current_user),
    user_repo: UserRepository = Depends(get_user_repository)
):
    """Get all users (admin only)"""
    if current_user.role not in ["admin", "manager"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    users = await user_repo.get_multi(skip, limit)
    return [UserResponse.model_validate(user) for user in users]

@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    current_user: AuthUserResponse = Depends(get_current_user),
    user_repo: UserRepository = Depends(get_user_repository)
):
    """Get user by ID"""
    # Users can only see their own profile unless they're admin
    if current_user.role not in ["admin", "manager"] and current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    user = await user_repo.get(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserResponse.model_validate(user)
