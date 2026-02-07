"""Table domain service"""

from datetime import datetime, time, timedelta
from typing import List, Optional
from ..entities.table import Table, TableCreate, TableUpdate, TableAvailability
from ..entities.booking import Booking
from ..repositories.table_repository import TableRepository
from ..repositories.booking_repository import BookingRepository


class TableService:
    """Table domain service"""
    
    def __init__(
        self, 
        table_repository: TableRepository,
        booking_repository: BookingRepository
    ):
        self.table_repository = table_repository
        self.booking_repository = booking_repository
    
    def create_table(self, table_create: TableCreate) -> Table:
        """Create a new table"""
        # Check if table number already exists
        existing_table = self.table_repository.get_by_number(table_create.table_number)
        if existing_table:
            raise ValueError("Table with this number already exists")
        
        return self.table_repository.create(table_create.dict())
    
    def update_table(self, table_id: int, table_update: TableUpdate) -> Optional[Table]:
        """Update table information"""
        # Check if table exists
        table = self.table_repository.get(table_id)
        if not table:
            return None
        
        update_data = table_update.dict(exclude_unset=True)
        return self.table_repository.update(table_id, update_data)
    
    def get_tables_by_capacity(self, party_size: int) -> List[Table]:
        """Get tables that can accommodate the party size"""
        return self.table_repository.get_by_capacity(party_size)
    
    def get_tables_by_location(self, location: str) -> List[Table]:
        """Get tables by location"""
        return self.table_repository.get_by_location(location)
    
    async def get_table_availability(
        self, 
        table_id: int, 
        date: datetime
    ) -> List[time]:
        """Get available time slots for a table on specific date"""
        return await self.table_repository.get_table_availability(table_id, date)
    
    async def get_daily_availability(
        self, 
        date: datetime,
        party_size: Optional[int] = None
    ) -> List[TableAvailability]:
        """Get availability for all tables on a specific date"""
        # Get all tables
        tables = await self.table_repository.get_multi()
        
        if party_size:
            tables = [table for table in tables if table.capacity >= party_size]
        
        availability_list = []
        
        for table in tables:
            # Check if table is available for the entire day
            start_of_day = date.replace(hour=0, minute=0, second=0, microsecond=0)
            end_of_day = start_of_day + timedelta(days=1)
            
            is_available = await self.table_repository.check_availability(
                table.id, start_of_day, end_of_day
            )
            
            # Get booking conflicts for more detailed info
            bookings = await self.booking_repository.get_table_bookings(
                table.id, start_of_day, end_of_day
            )
            
            availability = TableAvailability(
                table_id=table.id,
                table_number=table.table_number,
                capacity=table.capacity,
                is_available=is_available,
                booking_conflicts=[
                    {
                        "booking_id": res.id,
                        "start_time": res.booking_time,
                        "end_time": res.booking_time + timedelta(hours=res.duration_hours),
                        "party_size": res.party_size
                    }
                    for res in bookings
                ]
            )
            
            availability_list.append(availability)
        
        return availability_list
    
    async def find_best_table(
        self, 
        party_size: int, 
        preferred_time: datetime,
        duration_hours: float = 2.0
    ) -> Optional[Table]:
        """Find the best available table for a party size and time"""
        available_tables = await self.table_repository.get_available_tables(
            preferred_time, duration_hours, party_size
        )
        
        if not available_tables:
            return None
        
        # Find table with closest capacity to party size (optimal fit)
        best_table = min(
            available_tables, 
            key=lambda table: table.capacity - party_size
        )
        
        return best_table
