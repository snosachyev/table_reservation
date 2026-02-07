"""Authentication use cases"""

from datetime import timedelta
from typing import Optional
from ..dto.auth import LoginRequest, LoginResponse, RegisterRequest, UserResponse
from ...domain.services.auth_service import AuthService


class AuthUseCase:
    """Authentication use cases"""
    
    def __init__(self, auth_service: AuthService):
        self.auth_service = auth_service
    
    async def login(self, request: LoginRequest) -> LoginResponse:
        """Login user and return access token"""
        user = await self.auth_service.authenticate_user(request.email, request.password)
        if not user:
            raise ValueError("Invalid email or password")
        
        if not user.is_active:
            raise ValueError("User account is inactive")
        
        access_token_expires = timedelta(minutes=30)
        access_token = self.auth_service.create_access_token(
            data={"sub": user.email}, expires_delta=access_token_expires
        )
        
        return LoginResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse.model_validate(user)
        )
    
    async def register(self, request: RegisterRequest) -> UserResponse:
        """Register new user"""
        user = await self.auth_service.register_user(request)
        return UserResponse.model_validate(user)
    
    async def get_current_user(self, token: str) -> Optional[UserResponse]:
        """Get current user from token"""
        user = await self.auth_service.get_current_user(token)
        if user:
            return UserResponse.model_validate(user)
        return None
