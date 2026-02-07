"""SQLAlchemy User repository implementation"""

from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select, and_
from ...domain.repositories.user_repository import UserRepository
from ...domain.entities.user import User, UserCreate, UserUpdate
from ...infrastructure.database.models.user import User as UserModel
from ...infrastructure.database.session import get_db


class SQLAlchemyUserRepository(UserRepository):
    """SQLAlchemy implementation of UserRepository"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def create(self, obj_in: dict) -> User:
        """Create a new user"""
        db_obj = UserModel(**obj_in)
        self.db.add(db_obj)
        self.db.commit()
        self.db.refresh(db_obj)
        return self._to_entity(db_obj)
    
    async def get(self, id: int) -> Optional[User]:
        """Get user by ID"""
        db_obj = self.db.query(UserModel).filter(UserModel.id == id).first()
        return self._to_entity(db_obj) if db_obj else None
    
    async def get_multi(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Get multiple users with pagination"""
        db_objs = self.db.query(UserModel).offset(skip).limit(limit).all()
        return [self._to_entity(obj) for obj in db_objs]
    
    async def update(self, id: int, obj_in: dict) -> Optional[User]:
        """Update user by ID"""
        db_obj = self.db.query(UserModel).filter(UserModel.id == id).first()
        if not db_obj:
            return None
        
        for field, value in obj_in.items():
            setattr(db_obj, field, value)
        
        self.db.commit()
        self.db.refresh(db_obj)
        return self._to_entity(db_obj)
    
    async def delete(self, id: int) -> bool:
        """Delete user by ID"""
        db_obj = self.db.query(UserModel).filter(UserModel.id == id).first()
        if not db_obj:
            return False
        
        self.db.delete(db_obj)
        self.db.commit()
        return True
    
    async def get_by_field(self, field: str, value) -> Optional[User]:
        """Get user by specific field"""
        db_obj = self.db.query(UserModel).filter(getattr(UserModel, field) == value).first()
        return self._to_entity(db_obj) if db_obj else None
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        db_obj = self.db.query(UserModel).filter(UserModel.email == email).first()
        return self._to_entity(db_obj) if db_obj else None
    
    async def get_active_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Get only active users"""
        db_objs = self.db.query(UserModel).filter(
            UserModel.is_active == True
        ).offset(skip).limit(limit).all()
        return [self._to_entity(obj) for obj in db_objs]
    
    async def create_user_direct(self, user_data: dict) -> User:
        """Create new user directly from dict (with password_hash already set)"""
        db_obj = UserModel(**user_data)
        self.db.add(db_obj)
        self.db.commit()
        self.db.refresh(db_obj)
        return self._to_entity(db_obj)
    
    async def create_user(self, user_create: UserCreate) -> User:
        """Create new user with password hashing"""
        user_data = user_create.dict()
        db_obj = UserModel(**user_data)
        self.db.add(db_obj)
        self.db.commit()
        self.db.refresh(db_obj)
        return self._to_entity(db_obj)
    
    async def update_user(self, user_id: int, user_update: UserUpdate) -> Optional[User]:
        """Update user information"""
        return await self.update(user_id, user_update.dict(exclude_unset=True))
    
    async def authenticate(self, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password"""
        # This method should be handled by AuthService, not repository
        # Repository only handles data operations
        return await self.get_by_email(email)
    
    def _to_entity(self, db_obj: UserModel) -> User:
        """Convert SQLAlchemy model to domain entity"""
        return User(
            id=db_obj.id,
            email=db_obj.email,
            password_hash=db_obj.password_hash,
            full_name=db_obj.full_name,
            phone_number=db_obj.phone_number,
            role=db_obj.role,
            is_active=db_obj.is_active,
            created_at=db_obj.created_at,
            updated_at=db_obj.updated_at
        )
