"""CustomBase SQLAlchemy model"""

from sqlalchemy import Column, Integer, DateTime, func
from sqlalchemy.orm import declarative_base, declared_attr, DeclarativeBase


class CustomBase(DeclarativeBase):
    """Custom base class with common columns"""
    
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()
    
    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


# CustomBase = declarative_base(cls=CustomBase)
