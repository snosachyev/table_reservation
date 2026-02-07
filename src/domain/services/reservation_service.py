"""Booking domain service"""

from datetime import datetime, timedelta
from typing import List, Optional
from ..entities.booking import (
    Booking, 
    BookingCreate, 
    BookingUpdate,
    BookingStatus,
    BookingConflict
)
from ..entities.table import Table
from ..repositories.booking_repository import BookingRepository
from ..repositories.table_repository import TableRepository


class BookingService:
    """Booking domain service"""
    
    def __init__(
        self, 
        booking_repository: BookingRepository,
        table_repository: TableRepository
    ):
        self.booking_repository = booking_repository
        self.table_repository = table_repository
    
    async def create_booking(self, booking_create: BookingCreate, user_id: int) -> Booking:
        """Create a new booking"""
        # Check if table exists and has enough capacity
        table = await self.table_repository.get(booking_create.table_id)
        if not table:
            raise ValueError("Table not found")
        
        if table.capacity < booking_create.party_size:
            raise ValueError("Table capacity insufficient for party size")
        
        # Check for conflicts
        end_time = booking_create.booking_time + timedelta(hours=booking_create.duration_hours)
        conflicts = await self.booking_repository.get_conflicting_bookings(
            booking_create.table_id,
            booking_create.booking_time,
            end_time
        )
        
        if conflicts:
            conflict_info = BookingConflict(
                existing_booking_id=conflicts[0].id,
                conflict_time=conflicts[0].booking_time,
                conflict_duration=conflicts[0].duration_hours
            )
            raise ValueError(f"Booking conflicts with existing booking: {conflict_info}")
        
        # Create booking
        booking_data = booking_create.dict()
        booking_data["user_id"] = user_id
        booking_data["status"] = BookingStatus.PENDING
        
        return await self.booking_repository.create(booking_data)
    
    async def update_booking(
        self, 
        booking_id: int, 
        booking_update: BookingUpdate,
        user_id: Optional[int] = None
    ) -> Optional[Booking]:
        """Update an existing booking"""
        booking = await self.booking_repository.get(booking_id)
        if not booking:
            return None
        
        # Check user permissions
        if user_id and booking.user_id != user_id:
            raise ValueError("Not authorized to update this booking")
        
        # If updating time or table, check for conflicts
        update_data = booking_update.dict(exclude_unset=True)
        
        if "booking_time" in update_data or "table_id" in update_data or "duration_hours" in update_data:
            table_id = update_data.get("table_id", booking.table_id)
            start_time = update_data.get("booking_time", booking.booking_time)
            duration = update_data.get("duration_hours", booking.duration_hours)
            end_time = start_time + timedelta(hours=duration)
            
            conflicts = await self.booking_repository.get_conflicting_bookings(
                table_id, start_time, end_time, exclude_booking_id=booking_id
            )
            
            if conflicts:
                raise ValueError("Updated time conflicts with existing booking")
        
        return await self.booking_repository.update(booking_id, update_data)
    
    async def cancel_booking(self, booking_id: int, user_id: Optional[int] = None) -> Optional[Booking]:
        """Cancel a booking"""
        booking = await self.booking_repository.get(booking_id)
        if not booking:
            return None
        
        # Check user permissions
        if user_id and booking.user_id != user_id:
            raise ValueError("Not authorized to cancel this booking")
        
        return await self.booking_repository.cancel_booking(booking_id)
    
    async def confirm_booking(self, booking_id: int) -> Optional[Booking]:
        """Confirm a booking (admin action)"""
        return await self.booking_repository.confirm_booking(booking_id)
    
    async def get_user_bookings(self, user_id: int, skip: int = 0, limit: int = 100) -> List[Booking]:
        """Get all bookings for a user"""
        return await self.booking_repository.get_user_bookings(user_id, skip, limit)
    
    async def get_available_tables(
        self, 
        booking_time: datetime, 
        duration_hours: float,
        party_size: int
    ) -> List[Table]:
        """Get available tables for specific time and party size"""
        return await self.table_repository.get_available_tables(
            booking_time, duration_hours, party_size
        )
    
    async def check_booking_availability(
        self, 
        table_id: int, 
        start_time: datetime, 
        duration_hours: float
    ) -> bool:
        """Check if a table is available for a specific time slot"""
        end_time = start_time + timedelta(hours=duration_hours)
        return await self.table_repository.check_availability(table_id, start_time, end_time)
