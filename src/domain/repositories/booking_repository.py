"""Booking repository interface with extended functionality"""

from datetime import datetime, time, date
from typing import List, Optional
from .base import BaseRepository
from ..entities.booking import Booking, BookingCreate, BookingUpdate, BookingSearch


class BookingRepository(BaseRepository[Booking]):
    """Booking repository interface with extended functionality"""
    
    async def get_user_bookings(
        self, 
        user_id: int, 
        include_past: bool = False,
        skip: int = 0,
        limit: int = 100
    ) -> List[Booking]:
        """Get all bookings for a specific user"""
        pass
    
    async def get_table_bookings(
        self, 
        table_id: int, 
        booking_date: date
    ) -> List[Booking]:
        """Get all bookings for a table on specific date"""
        pass
    
    async def get_table_bookings_range(
        self, 
        table_id: int, 
        start_time: datetime, 
        end_time: datetime
    ) -> List[Booking]:
        """Get all bookings for a table within time range"""
        pass
    
    async def get_conflicting_bookings(
        self, 
        table_id: int, 
        booking_date: date, 
        booking_time: time
    ) -> List[Booking]:
        """Get bookings that conflict with given time slot (2-hour slot)"""
        pass
    
    async def get_conflicting_bookings_range(
        self, 
        table_id: int, 
        start_time: datetime, 
        end_time: datetime,
        exclude_booking_id: Optional[int] = None
    ) -> List[Booking]:
        """Get bookings that conflict with given time range"""
        pass
    
    async def get_active_bookings(self) -> List[Booking]:
        """Get all active and future bookings"""
        pass
    
    async def cancel_booking(self, booking_id: int) -> Optional[Booking]:
        """Cancel a booking"""
        pass
    
    async def confirm_booking(self, booking_id: int) -> Optional[Booking]:
        """Confirm a booking"""
        pass
    
    async def can_cancel_booking(self, booking_id: int) -> bool:
        """Check if booking can be cancelled (not less than 1 hour before)"""
        pass
    
    async def search_bookings(self, search: BookingSearch) -> List[Booking]:
        """Search bookings by various criteria"""
        pass
    
    async def get_upcoming_bookings(
        self, 
        user_id: Optional[int] = None
    ) -> List[Booking]:
        """Get upcoming bookings"""
        pass
    
    async def get_past_bookings(
        self, 
        user_id: Optional[int] = None
    ) -> List[Booking]:
        """Get past bookings"""
        pass