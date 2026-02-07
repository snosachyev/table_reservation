"""Booking entity for restaurant booking system"""

from datetime import datetime, time, timedelta
from typing import Optional
from pydantic import BaseModel, ConfigDict
from enum import Enum


class BookingStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"


DEFAULT_BOOKING_HOURS = 2  # фиксированная длительность бронирования

class Booking(BaseModel):
    """Restaurant booking entity"""
    
    id: Optional[int] = None
    user_id: int
    table_id: int
    date: datetime
    time: time
    status: BookingStatus = BookingStatus.PENDING
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    
    # ✅ Pydantic v2 config
    model_config = ConfigDict(
        from_attributes=True,
        protected_namespaces=()  # разрешает любые поля, включая model_*
    )

    def overlaps_with(self, other: "Booking") -> bool:
        """Check if two bookings overlap (same table, same date)."""
        if self.table_id != other.table_id or self.date != other.date:
            return False

        start1 = datetime.combine(self.date, self.time)
        end1 = self.get_end_time()

        start2 = datetime.combine(other.date, other.time)
        end2 = other.get_end_time()

        return start1 < end2 and start2 < end1


    def get_end_time(self) -> datetime:
        """Return the datetime when this booking ends (fixed duration)."""
        start = datetime.combine(self.date, self.time)
        return start + timedelta(hours=DEFAULT_BOOKING_HOURS)


class BookingCreate(BaseModel):
    """Booking creation DTO"""
    table_id: int
    date: datetime
    time: time


class BookingUpdate(BaseModel):
    """Booking update DTO"""
    date: Optional[datetime] = None
    time: Optional[time] = None


class BookingSearch(BaseModel):
    """Booking update DTO"""
    query: str


class BookingResponse(BaseModel):
    """Booking response DTO"""
    id: Optional[int] = None
    user_id: int
    table_id: int
    table_number: Optional[str] = None
    date: datetime
    time: time
    status: BookingStatus
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class AvailableTable(BaseModel):
    """Available table information"""
    table_id: int
    table_number: str
    capacity: int
    available_slots: list[time]
