"""Booking use cases"""

from datetime import date, time
from typing import List, Optional
from ..dto.booking import (
    BookingCreateRequest,
    BookingResponse,
    BookingUpdateRequest,
    AvailableTablesRequest
)
from ...domain.services.booking_service import BookingService
from ...domain.services.table_service import TableService


class BookingUseCase:
    """Booking use cases"""
    
    def __init__(
        self, 
        booking_service: BookingService,
        table_service: TableService
    ):
        self.booking_service = booking_service
        self.table_service = table_service
    
    async def create_booking(
        self, 
        request: BookingCreateRequest, 
        user_id: int
    ) -> BookingResponse:
        """Create a new booking"""
        booking = await self.booking_service.create_booking(request, user_id)
        return BookingResponse.model_validate(booking)
    
    async def get_my_bookings(
        self, 
        user_id: int, 
        include_past: bool = False
    ) -> List[BookingResponse]:
        """Get current user's bookings"""
        bookings = self.booking_service.get_user_bookings(user_id, include_past)
        return [BookingResponse.model_validate(booking) for booking in bookings]
    
    async def update_booking(
        self, 
        booking_id: int, 
        request: BookingUpdateRequest,
        user_id: Optional[int] = None
    ) -> Optional[BookingResponse]:
        """Update an existing booking"""
        booking = self.booking_service.update_booking(
            booking_id, request, user_id
        )
        if booking:
            return BookingResponse.model_validate(booking)
        return None
    
    async def cancel_booking(
        self, 
        booking_id: int, 
        user_id: Optional[int] = None
    ) -> Optional[BookingResponse]:
        """Cancel a booking"""
        booking = self.booking_service.cancel_booking(booking_id, user_id)
        if booking:
            return BookingResponse.model_validate(booking)
        return None
    
    async def get_available_tables(self, request: AvailableTablesRequest) -> List[dict]:
        """Get available tables for specific date"""
        available_tables = await self.booking_service.get_available_tables(request.date)
        
        return [
            {
                "table_id": table.table_id,
                "table_number": table.table_number,
                "capacity": table.capacity,
                "available_slots": [slot.isoformat() for slot in table.available_slots]
            }
            for table in available_tables
        ]
    
    async def get_booking_details(self, booking_id: int) -> Optional[BookingResponse]:
        """Get detailed information about a specific booking"""
        booking = self.booking_service.booking_repository.get(booking_id)
        if booking:
            return BookingResponse.model_validate(booking)
        return None
