"""Booking domain service"""

from datetime import datetime, time, date, timedelta
from typing import List, Optional
from ..entities.booking import (
    Booking, 
    BookingCreate, 
    BookingUpdate,
    BookingStatus,
    AvailableTable
)
from ..entities.table import Table
from ..repositories.booking_repository import BookingRepository
from ..repositories.table_repository import TableRepository


class BookingService:
    """Booking domain service with restaurant business logic"""
    
    # Restaurant working hours
    OPENING_TIME = time(12, 0)  # 12:00
    CLOSING_TIME = time(22, 0)  # 22:00
    BOOKING_DURATION = 2  # hours
    CANCELLATION_DEADLINE = 1  # hour before booking
    
    def __init__(
        self, 
        booking_repository: BookingRepository,
        table_repository: TableRepository
    ):
        self.booking_repository = booking_repository
        self.table_repository = table_repository
    
    async def create_booking(self, booking_create: BookingCreate, user_id: int) -> Booking:
        """Create a new booking with business validation"""
        # Validate booking time is within working hours
        if not self._is_within_working_hours(booking_create.time):
            raise ValueError(f"Booking time must be between {self.OPENING_TIME} and {self.CLOSING_TIME}")
        
        # Check if table exists
        table = await self.table_repository.get(booking_create.table_id)
        if not table:
            raise ValueError("Table not found")
        
        # Check for conflicts
        conflicts = self.booking_repository.get_conflicting_bookings(
            booking_create.table_id,
            booking_create.date,
            booking_create.time
        )
        
        if conflicts:
            raise ValueError("Table is already booked for this time slot")
        
        # Create booking
        booking_data = booking_create.dict()
        booking_data["user_id"] = user_id
        booking_data["status"] = BookingStatus.PENDING
        
        return self.booking_repository.create(booking_data)
    
    def update_booking(
        self, 
        booking_id: int, 
        booking_update: BookingUpdate,
        user_id: Optional[int] = None
    ) -> Optional[Booking]:
        """Update an existing booking"""
        booking = self.booking_repository.get(booking_id)
        if not booking:
            return None
        
        # Check user permissions
        if user_id and booking.user_id != user_id:
            raise ValueError("Not authorized to update this booking")
        
        # If updating time, check for conflicts
        if booking_update.date or booking_update.time:
            new_date = booking_update.date or booking.date
            new_time = booking_update.time or booking.time
            
            # Validate new time is within working hours
            if not self._is_within_working_hours(new_time):
                raise ValueError(f"Booking time must be between {self.OPENING_TIME} and {self.CLOSING_TIME}")
            
            # Check for conflicts (excluding current booking)
            conflicts = self.booking_repository.get_conflicting_bookings(
                booking.table_id,
                new_date,
                new_time
            )
            
            # Filter out the current booking from conflicts
            conflicts = [c for c in conflicts if c.id != booking_id]
            
            if conflicts:
                raise ValueError("Table is already booked for this time slot")
        
        update_data = booking_update.dict(exclude_unset=True)
        return self.booking_repository.update(booking_id, update_data)
    
    def cancel_booking(self, booking_id: int, user_id: Optional[int] = None) -> Optional[Booking]:
        """Cancel a booking with business rules"""
        booking = self.booking_repository.get(booking_id)
        if not booking:
            return None
        
        # Check user permissions
        if user_id and booking.user_id != user_id:
            raise ValueError("Not authorized to cancel this booking")
        
        # Check cancellation deadline
        if not self.booking_repository.can_cancel_booking(booking_id):
            booking_datetime = datetime.combine(booking.date, booking.time)
            if booking_datetime <= datetime.now() + timedelta(hours=self.CANCELLATION_DEADLINE):
                raise ValueError("Booking can only be cancelled at least 1 hour before the booking time")
        
        return self.booking_repository.cancel_booking(booking_id)
    
    def get_user_bookings(self, user_id: int, include_past: bool = False) -> List[Booking]:
        """Get all bookings for a user"""
        return self.booking_repository.get_user_bookings(user_id, include_past)
    
    async def get_available_tables(self, booking_date: date) -> List[AvailableTable]:
        """Get available tables for a specific date"""
        tables = await self.table_repository.get_multi()
        available_tables = []
        
        for table in tables:
            # Get all bookings for this table on the given date
            bookings = self.booking_repository.get_table_bookings(table.id, booking_date)
            
            # Generate available time slots
            available_slots = self._generate_available_slots(bookings)
            
            if available_slots:  # Only include tables with available slots
                available_tables.append(AvailableTable(
                    table_id=table.id,
                    table_number=table.table_number,
                    capacity=table.capacity,
                    available_slots=available_slots
                ))
        
        return available_tables
    
    def _is_within_working_hours(self, booking_time: time) -> bool:
        """Check if booking time is within restaurant working hours"""
        return self.OPENING_TIME <= booking_time < self.CLOSING_TIME
    
    def _generate_available_slots(self, bookings: List[Booking]) -> List[time]:
        """Generate available 2-hour time slots considering existing bookings"""
        # Generate all possible 2-hour slots from 12:00 to 20:00 (last booking starts at 20:00)
        all_slots = []
        current_time = self.OPENING_TIME
        
        while current_time <= time(20, 0):  # Last booking can start at 20:00
            all_slots.append(current_time)
            # Add 30 minutes to get to next potential slot
            current_time = (datetime.combine(date.today(), current_time) + timedelta(minutes=30)).time()
        
        # Remove slots that conflict with existing bookings
        available_slots = []
        for slot in all_slots:
            slot_end = (datetime.combine(date.today(), slot) + timedelta(hours=self.BOOKING_DURATION)).time()
            
            # Check if this slot conflicts with any booking
            is_conflicted = False
            for booking in bookings:
                booking_end = (datetime.combine(date.today(), booking.time) + timedelta(hours=self.BOOKING_DURATION)).time()
                
                # Check overlap
                if not (slot_end <= booking.time or slot >= booking_end):
                    is_conflicted = True
                    break
            
            if not is_conflicted:
                available_slots.append(slot)
        
        return available_slots
