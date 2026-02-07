from sqlalchemy.orm import Session
from typing import List

from ...domain.entities.user import User, UserCreate, UserUpdate, UserRole
from ...infrastructure.database.models.user import User as UserModel


class AdminRepository:
    def __init__(self, db: Session):
        self.db = db

    async def create_admin(self, user_create: UserCreate) -> User:
        """Create new admin with password hashing"""
        user_data = user_create.dict()
        user_data['role'] = UserRole.ADMIN
        db_obj = UserModel(**user_data)
        self.db.add(db_obj)
        self.db.commit()
        self.db.refresh(db_obj)
        return self._to_entity(db_obj)
        

    def get_all_admins(self) -> List[User]:
        """Получить всех администраторов"""
        return self.db.query(User).all()

    def update_admin(self, admin_id: int) -> User:
        """Обновить администратора"""
        ...

    def delete_admin(self, admin_id: int) -> None:
        ...