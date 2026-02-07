"""Booking SQLAlchemy model"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum, Text
from sqlalchemy.orm import relationship
from ..base import CustomBase
from ....domain.entities.booking import BookingStatus


class Booking(CustomBase):
    """Booking SQLAlchemy model"""
    
    __tablename__ = "bookings"
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    table_id = Column(Integer, ForeignKey("tables.id"), nullable=False)
    booking_time = Column(DateTime(timezone=True), nullable=False)
    duration_hours = Column(Float, default=2.0, nullable=False)
    party_size = Column(Integer, nullable=False)
    status = Column(Enum(BookingStatus), default=BookingStatus.PENDING, nullable=False)
    special_requests = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)
    confirmed_at = Column(DateTime(timezone=True), nullable=True)
    cancelled_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    # user = relationship("User", back_populates="bookings")  # Commented out - using bookings now
    # table = relationship("Table", back_populates="bookings")  # Commented out - using bookings now
    
    def __repr__(self):
        return f"<Booking(id={self.id}, user_id={self.user_id}, table_id={self.table_id})>"
