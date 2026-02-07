"""SQLAlchemy Table repository implementation"""

from datetime import datetime, time, timedelta
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select, and_, or_, func
from ...domain.repositories.table_repository import TableRepository
from ...domain.entities.table import Table, TableCreate, TableUpdate
from ...infrastructure.database.models.table import Table as TableModel
from ...infrastructure.database.models.booking import Booking as BookingModel


class SQLAlchemyTableRepository(TableRepository):
    """SQLAlchemy implementation of TableRepository"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def create(self, obj_in: dict) -> Table:
        """Create a new table"""
        db_obj = TableModel(**obj_in)
        self.db.add(db_obj)
        self.db.commit()
        self.db.refresh(db_obj)
        return self._to_entity(db_obj)
    
    async def get(self, id: int) -> Optional[Table]:
        """Get table by ID"""
        db_obj = self.db.query(TableModel).filter(TableModel.id == id).first()
        return self._to_entity(db_obj) if db_obj else None
    
    async def get_multi(self, skip: int = 0, limit: int = 100) -> List[Table]:
        """Get multiple tables with pagination"""
        db_objs = self.db.query(TableModel).offset(skip).limit(limit).all()
        return [self._to_entity(obj) for obj in db_objs]
    
    async def update(self, id: int, obj_in: dict) -> Optional[Table]:
        """Update table by ID"""
        db_obj = self.db.query(TableModel).filter(TableModel.id == id).first()
        if not db_obj:
            return None
        
        for field, value in obj_in.items():
            setattr(db_obj, field, value)
        
        self.db.commit()
        self.db.refresh(db_obj)
        return self._to_entity(db_obj)
    
    async def delete(self, id: int) -> bool:
        """Delete table by ID"""
        db_obj = self.db.query(TableModel).filter(TableModel.id == id).first()
        if not db_obj:
            return False
        
        self.db.delete(db_obj)
        self.db.commit()
        return True
    
    async def get_by_field(self, field: str, value) -> Optional[Table]:
        """Get table by specific field"""
        db_obj = self.db.query(TableModel).filter(getattr(TableModel, field) == value).first()
        return self._to_entity(db_obj) if db_obj else None
    
    async def get_by_number(self, table_number: str) -> Optional[Table]:
        """Get table by table number"""
        db_obj = self.db.query(TableModel).filter(TableModel.table_number == table_number).first()
        return self._to_entity(db_obj) if db_obj else None
    
    async def get_available_tables(
        self, 
        booking_time: datetime, 
        duration_hours: float,
        party_size: int
    ) -> List[Table]:
        """Get available tables for specific time and party size"""
        end_time = booking_time + timedelta(hours=duration_hours)
        
        # Subquery to get tables with conflicting bookings
        conflicting_tables = self.db.query(BookingModel.table_id).filter(
            and_(
                BookingModel.status.in_(["pending", "confirmed"]),
                or_(
                    and_(
                        BookingModel.date == booking_time.date(),
                        BookingModel.time <= booking_time.time(),
                        # 2-hour fixed slot
                        datetime.combine(BookingModel.date, BookingModel.time) + timedelta(hours=2) > booking_time
                    ),
                    and_(
                        BookingModel.date == end_time.date(),
                        BookingModel.time < end_time.time(),
                        # 2-hour fixed slot
                        datetime.combine(BookingModel.date, BookingModel.time) + timedelta(hours=2) >= end_time
                    ),
                    and_(
                        BookingModel.date == booking_time.date(),
                        BookingModel.time >= booking_time.time(),
                        # 2-hour fixed slot
                        datetime.combine(BookingModel.date, BookingModel.time) + timedelta(hours=2) <= end_time
                    )
                )
            )
        ).subquery()
        
        # Get tables that are not conflicting and have enough capacity
        db_objs = self.db.query(TableModel).filter(
            and_(
                TableModel.capacity >= party_size,
                TableModel.status == "available",
                ~TableModel.id.in_(conflicting_tables)
            )
        ).all()
        
        return [self._to_entity(obj) for obj in db_objs]
    
    async def get_by_capacity(
        self, 
        min_capacity: int, 
        max_capacity: Optional[int] = None
    ) -> List[Table]:
        """Get tables by capacity range"""
        query = self.db.query(TableModel).filter(TableModel.capacity >= min_capacity)
        
        if max_capacity:
            query = query.filter(TableModel.capacity <= max_capacity)
        
        db_objs = query.all()
        return [self._to_entity(obj) for obj in db_objs]
    
    async def get_by_location(self, location: str) -> List[Table]:
        """Get tables by location"""
        db_objs = self.db.query(TableModel).filter(TableModel.location == location).all()
        return [self._to_entity(obj) for obj in db_objs]
    
    async def check_availability(
        self, 
        table_id: int, 
        start_time: datetime, 
        end_time: datetime
    ) -> bool:
        """Check if table is available for specific time slot"""
        conflicting_bookings = self.db.query(BookingModel).filter(
            and_(
                BookingModel.table_id == table_id,
                BookingModel.status.in_(["pending", "confirmed"]),
                or_(
                    and_(
                        BookingModel.date == start_time.date(),
                        BookingModel.time <= start_time.time(),
                        # 2-hour fixed slot
                        datetime.combine(BookingModel.date, BookingModel.time) + timedelta(hours=2) > start_time
                    ),
                    and_(
                        BookingModel.date == end_time.date(),
                        BookingModel.time < end_time.time(),
                        # 2-hour fixed slot
                        datetime.combine(BookingModel.date, BookingModel.time) + timedelta(hours=2) >= end_time
                    ),
                    and_(
                        BookingModel.date == start_time.date(),
                        BookingModel.time >= start_time.time(),
                        # 2-hour fixed slot
                        datetime.combine(BookingModel.date, BookingModel.time) + timedelta(hours=2) <= end_time
                    )
                )
            )
        ).count()
        
        return conflicting_bookings == 0
    
    async def get_table_availability(
        self, 
        table_id: int, 
        date: datetime
    ) -> List[time]:
        """Get available time slots for a table on specific date"""
        # This is a simplified implementation
        # In production, you'd want to generate time slots based on restaurant hours
        start_of_day = date.replace(hour=10, minute=0, second=0, microsecond=0)  # 10 AM
        end_of_day = date.replace(hour=22, minute=0, second=0, microsecond=0)   # 10 PM
        
        # Get all bookings for this table on this date
        bookings = self.db.query(BookingModel).filter(
            and_(
                BookingModel.table_id == table_id,
                BookingModel.date == date,
                BookingModel.status.in_(["pending", "confirmed"])
            )
        ).all()
        
        # Generate available time slots (simplified - every 30 minutes)
        available_slots = []
        current_time = start_of_day
        
        while current_time < end_of_day:
            slot_end = current_time + timedelta(minutes=30)
            
            # Check if this slot conflicts with any booking
            is_available = True
            for booking in bookings:
                booking_start = datetime.combine(booking.date, booking.time)
                booking_end = booking_start + timedelta(hours=2)  # Fixed 2-hour slot
                if not (slot_end <= booking_start or current_time >= booking_end):
                    is_available = False
                    break
            
            if is_available:
                available_slots.append(current_time.time())
            
            current_time = slot_end
        
        return available_slots
    
    def _to_entity(self, db_obj: TableModel) -> Table:
        """Convert SQLAlchemy model to domain entity"""
        return Table(
            id=db_obj.id,
            table_number=db_obj.table_number,
            capacity=db_obj.capacity,
            min_capacity=db_obj.min_capacity,
            location=db_obj.location,
            status=db_obj.status,
            features=db_obj.features,
            created_at=db_obj.created_at,
            updated_at=db_obj.updated_at
        )
