"""User repository interface"""

from typing import List, Optional
from .base import BaseRepository
from ..entities.user import User, UserCreate, UserUpdate


class UserRepository(BaseRepository[User]):
    """User repository interface"""
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        pass
    
    async def get_active_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Get only active users"""
        pass
    
    async def create_user(self, user_create: UserCreate) -> User:
        """Create new user with password hashing"""
        pass
    
    async def update_user(self, user_id: int, user_update: UserUpdate) -> Optional[User]:
        """Update user information"""
        pass
    
    async def authenticate(self, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password"""
        pass
