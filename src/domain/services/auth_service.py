"""Authentication domain service"""

from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from src.domain.services.password import pwd_context

from ..entities.user import User, UserCreate
from ..repositories.user_repository import UserRepository


class AuthService:
    """Authentication domain service"""
    
    def __init__(self, user_repository: UserRepository, secret_key: str):
        self.user_repository = user_repository
        self.secret_key = secret_key
        self.pwd_context = pwd_context
        self.algorithm = "HS256"
        self.access_token_expire_minutes = 60  # 1 hour as per requirements
    
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify password against hash"""
        return self.pwd_context.verify(plain_password, hashed_password)
    
    def get_password_hash(self, password: str) -> str:
        """Generate password hash"""
        return self.pwd_context.hash(password)
    
    async def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password"""
        user = await self.user_repository.get_by_email(email)
        if not user:
            return None
        if not self.verify_password(password, user.password_hash):
            return None
        return user
    
    def create_access_token(self, data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """Create JWT access token"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=self.access_token_expire_minutes)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[dict]:
        """Verify JWT token and return payload"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except JWTError:
            return None
    
    async def register_user(self, user_create: UserCreate) -> User:
        """Register new user"""
        # Check if user already exists
        existing_user = await self.user_repository.get_by_email(user_create.email)
    
        if existing_user:
            raise ValueError("User with this email already exists")
        
        # Hash password

        password_hash = self.get_password_hash(user_create.password)

        # Create user data
        user_data = user_create.dict()
        user_data["password_hash"] = password_hash
        del user_data["password"]
        
        return await self.user_repository.create_user_direct(user_data)
    
    async def get_current_user(self, token: str) -> Optional[User]:
        """Get current user from token"""
        payload = self.verify_token(token)
        if payload is None:
            return None
        
        email: str = payload.get("sub")
        if email is None:
            return None
        
        user = await self.user_repository.get_by_email(email)
        return user
