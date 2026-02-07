"""Table repository interface"""

from datetime import datetime, time
from typing import List, Optional
from .base import BaseRepository
from ..entities.table import Table, TableCreate, TableUpdate, TableAvailability


class TableRepository(BaseRepository[Table]):
    """Table repository interface"""
    
    async def get_by_number(self, table_number: str) -> Optional[Table]:
        """Get table by table number"""
        pass
    
    async def get_available_tables(
        self, 
        booking_time: datetime, 
        duration_hours: float,
        party_size: int
    ) -> List[Table]:
        """Get available tables for specific time and party size"""
        pass
    
    async def get_by_capacity(
        self, 
        min_capacity: int, 
        max_capacity: Optional[int] = None
    ) -> List[Table]:
        """Get tables by capacity range"""
        pass
    
    async def get_by_location(self, location: str) -> List[Table]:
        """Get tables by location"""
        pass
    
    async def check_availability(
        self, 
        table_id: int, 
        start_time: datetime, 
        end_time: datetime
    ) -> bool:
        """Check if table is available for specific time slot"""
        pass
    
    async def get_table_availability(
        self, 
        table_id: int, 
        date: datetime
    ) -> List[time]:
        """Get available time slots for a table on specific date"""
        pass
