"""Authentication API endpoints"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from ...infrastructure.database.session import get_db
from ...application.use_cases.auth_use_case import AuthUseCase
from ...application.dto.auth import LoginRequest, LoginResponse, RegisterRequest, UserResponse
from ...domain.services.auth_service import AuthService
from ...infrastructure.repositories.user_repository import SQLAlchemyUserRepository


router = APIRouter()
security = HTTPBearer()

def get_auth_use_case(db: Session = Depends(get_db)) -> AuthUseCase:
    """Get auth use case instance"""
    user_repo = SQLAlchemyUserRepository(db)
    auth_service = AuthService(user_repo, "your-secret-key-change-in-production")
    return AuthUseCase(auth_service)

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    auth_use_case: AuthUseCase = Depends(get_auth_use_case)
) -> UserResponse:
    """Get current authenticated user"""
    user = await auth_use_case.get_current_user(credentials.credentials)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: RegisterRequest,
    auth_use_case: AuthUseCase = Depends(get_auth_use_case)
):
    """Register a new user"""
    try:
        return await auth_use_case.register(user_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.post("/login", response_model=LoginResponse)
async def login(
    login_data: LoginRequest,
    auth_use_case: AuthUseCase = Depends(get_auth_use_case)
):
    """Login user and return access token"""
    try:
        return await auth_use_case.login(login_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )

@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: UserResponse = Depends(get_current_user)
):
    """Get current user information"""
    return current_user

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "auth-service"
    }
