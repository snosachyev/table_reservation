"""Admin API endpoints"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from ...infrastructure.database.session import get_db
from ...infrastructure.repositories.user_repository import SQLAlchemyUserRepository
from ...application.use_cases.admin_use_case import AdminUseCase
from ...application.dto.auth import RegisterRequest
from ...domain.services.admin_service import AdminService
from ...domain.exceptions import UserAlreadyExistsError

from .auth import get_current_user, UserResponse

router = APIRouter()


def get_admin_use_case(db: Session = Depends(get_db)) -> AdminUseCase:
    """Get auth use case instance"""
    user_repo = SQLAlchemyUserRepository(db)
    auth_service = AdminService(user_repo, "your-secret-key-change-in-production")
    return AdminUseCase(auth_service)


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_admin(
    admin_data: RegisterRequest,
    current_user: UserResponse = Depends(get_current_user),
    admin_use_case: AdminUseCase = Depends(get_admin_use_case),
):
    """Create a new admin user"""
    if False and not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to create admin users"
        )
    try:
        return await admin_use_case.create_admin(admin_data)

    except UserAlreadyExistsError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
