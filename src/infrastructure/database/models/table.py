"""Table SQLAlchemy model"""

from sqlalchemy import Column, String, Integer, Boolean, Enum, JSON
from sqlalchemy.orm import relationship
from ..base import CustomBase
from ....domain.entities.table import TableStatus


class Table(CustomBase):
    """Table SQLAlchemy model"""
    
    __tablename__ = "tables"
    
    table_number = Column(String, unique=True, nullable=False)
    capacity = Column(Integer, nullable=False)
    min_capacity = Column(Integer, default=1, nullable=False)
    location = Column(String, nullable=True)
    status = Column(Enum(TableStatus), default=TableStatus.AVAILABLE, nullable=False)
    features = Column(JSON, nullable=True)  # Store as JSON array
    
    # Relationships
    bookings = relationship("Booking", back_populates="table")
    
    def __repr__(self):
        return f"<Table(id={self.id}, number={self.table_number}, capacity={self.capacity})>"
