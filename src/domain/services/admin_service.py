"""Authentication domain service"""

from ..entities.user import User, UserCreate, UserRole
from ..exceptions import UserAlreadyExistsError
from .auth_service import AuthService


class AdminService(AuthService):
    """Admin domain service"""

    async def register_admin(self, user_create: UserCreate) -> User:
        """Register new user"""
        # Check if user already exists
        existing_user = await self.user_repository.get_by_email(user_create.email)

        if existing_user:
            raise UserAlreadyExistsError(
                "User with this email already exists"
            )
        
        # Hash password
        password_hash = self.get_password_hash(user_create.password)
        
        # Create user data
        admin_data = user_create.dict()
        admin_data["password_hash"] = password_hash
        admin_data['role'] = UserRole.ADMIN
        del admin_data["password"]
        
        return await self.user_repository.create_user_direct(admin_data)
    