"""Table management use cases"""

from datetime import datetime
from typing import List, Optional
from ..dto.table import (
    TableCreateRequest,
    TableResponse,
    TableUpdateRequest,
    TableAvailabilityRequest,
    TableAvailabilityResponse
)
from ...domain.services.table_service import TableService


class TableUseCase:
    """Table management use cases"""
    
    def __init__(self, table_service: TableService):
        self.table_service = table_service
    
    async def create_table(self, request: TableCreateRequest) -> TableResponse:
        """Create a new table"""
        table = await self.table_service.create_table(request)
        return TableResponse.model_validate(table)
    
    async def get_table(self, table_id: int) -> Optional[TableResponse]:
        """Get table by ID"""
        table = await self.table_service.table_repository.get(table_id)
        if table:
            return TableResponse.model_validate(table)
        return None
    
    async def get_all_tables(self, skip: int = 0, limit: int = 100) -> List[TableResponse]:
        """Get all tables with pagination"""
        tables = await self.table_service.table_repository.get_multi(skip, limit)
        return [TableResponse.model_validate(table) for table in tables]
    
    async def update_table(self, table_id: int, request: TableUpdateRequest) -> Optional[TableResponse]:
        """Update table information"""
        table = await self.table_service.update_table(table_id, request)
        if table:
            return TableResponse.model_validate(table)
        return None
    
    async def delete_table(self, table_id: int) -> bool:
        """Delete a table"""
        return await self.table_service.table_repository.delete(table_id)
    
    async def get_tables_by_capacity(self, party_size: int) -> List[TableResponse]:
        """Get tables that can accommodate the party size"""
        tables = await self.table_service.get_tables_by_capacity(party_size)
        return [TableResponse.model_validate(table) for table in tables]
    
    async def get_tables_by_location(self, location: str) -> List[TableResponse]:
        """Get tables by location"""
        tables = await self.table_service.get_tables_by_location(location)
        return [TableResponse.model_validate(table) for table in tables]
    
    async def get_table_availability(self, request: TableAvailabilityRequest) -> TableAvailabilityResponse:
        """Get available time slots for a table on specific date"""
        available_times = await self.table_service.get_table_availability(
            request.table_id, request.date
        )
        
        return TableAvailabilityResponse(
            table_id=request.table_id,
            date=request.date,
            available_times=available_times
        )
    
    async def get_daily_availability(
        self, 
        date: datetime,
        party_size: Optional[int] = None
    ) -> List[TableAvailabilityResponse]:
        """Get availability for all tables on a specific date"""
        availability_list = await self.table_service.get_daily_availability(date, party_size)
        
        return [
            TableAvailabilityResponse(
                table_id=avail.table_id,
                table_number=avail.table_number,
                date=date,
                is_available=avail.is_available,
                capacity=avail.capacity,
                booking_conflicts=avail.booking_conflicts
            )
            for avail in availability_list
        ]
    
    async def find_best_table(
        self, 
        party_size: int, 
        preferred_time: datetime,
        duration_hours: float = 2.0
    ) -> Optional[TableResponse]:
        """Find the best available table for a party size and time"""
        table = await self.table_service.find_best_table(
            party_size, preferred_time, duration_hours
        )
        if table:
            return TableResponse.model_validate(table)
        return None
