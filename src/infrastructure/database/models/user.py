"""User SQLAlchemy model"""

from sqlalchemy import Column, String, Boolean, Enum
from sqlalchemy.orm import relationship
from ..base import CustomBase
from ....domain.entities.user import UserRole


class User(CustomBase):
    """User SQLAlchemy model"""
    
    __tablename__ = "users"
    
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    phone_number = Column(String, nullable=True)
    role = Column(Enum(UserRole), default=UserRole.CUSTOMER, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Relationships
    bookings = relationship("Booking", back_populates="user")
    
    def __repr__(self):
        return f"<User(id={self.id}, email={self.email})>"
