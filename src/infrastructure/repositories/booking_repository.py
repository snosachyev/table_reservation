"""SQLAlchemy Booking repository implementation"""

from datetime import date, time, datetime, timedelta
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import select, and_, or_
from ...domain.repositories.booking_repository import BookingRepository
from ...domain.entities.booking import Booking, BookingCreate, BookingUpdate
from ...infrastructure.database.models.booking import Booking as BookingModel


class SQLAlchemyBookingRepository(BookingRepository):
    """SQLAlchemy implementation of BookingRepository"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, obj_in: dict) -> Booking:
        """Create a new booking"""
        db_obj = BookingModel(**obj_in)
        self.db.add(db_obj)
        self.db.commit()
        self.db.refresh(db_obj)
        return self._to_entity(db_obj)
    
    def get(self, id: int) -> Optional[Booking]:
        """Get booking by ID"""
        db_obj = self.db.query(BookingModel).filter(BookingModel.id == id).first()
        return self._to_entity(db_obj) if db_obj else None
    
    def get_multi(self, skip: int = 0, limit: int = 100) -> List[Booking]:
        """Get multiple bookings with pagination"""
        db_objs = self.db.query(BookingModel).offset(skip).limit(limit).all()
        return [self._to_entity(obj) for obj in db_objs]
    
    def update(self, id: int, obj_in: dict) -> Optional[Booking]:
        """Update booking by ID"""
        db_obj = self.db.query(BookingModel).filter(BookingModel.id == id).first()
        if not db_obj:
            return None
        
        for field, value in obj_in.items():
            setattr(db_obj, field, value)
        
        self.db.commit()
        self.db.refresh(db_obj)
        return self._to_entity(db_obj)
    
    def delete(self, id: int) -> bool:
        """Delete booking by ID"""
        db_obj = self.db.query(BookingModel).filter(BookingModel.id == id).first()
        if not db_obj:
            return False
        
        self.db.delete(db_obj)
        self.db.commit()
        return True
    
    def get_by_field(self, field: str, value) -> Optional[Booking]:
        """Get booking by specific field"""
        db_obj = self.db.query(BookingModel).filter(getattr(BookingModel, field) == value).first()
        return self._to_entity(db_obj) if db_obj else None
    
    def get_user_bookings(
        self, 
        user_id: int, 
        include_past: bool = False
    ) -> List[Booking]:
        """Get all bookings for a specific user"""
        query = self.db.query(BookingModel).filter(BookingModel.user_id == user_id)
        
        if not include_past:
            # Only get active and future bookings
            today = date.today()
            query = query.filter(
                or_(
                    BookingModel.date > today,
                    and_(
                        BookingModel.date == today,
                        BookingModel.time >= datetime.now().time()
                    )
                )
            )
        
        db_objs = query.order_by(BookingModel.date, BookingModel.time).all()
        return [self._to_entity(obj) for obj in db_objs]
    
    def get_table_bookings(
        self, 
        table_id: int, 
        booking_date: date
    ) -> List[Booking]:
        """Get all bookings for a table on specific date"""
        db_objs = self.db.query(BookingModel).filter(
            and_(
                BookingModel.table_id == table_id,
                BookingModel.date == booking_date,
                BookingModel.status.in_(["pending", "confirmed"])
            )
        ).all()
        
        return [self._to_entity(obj) for obj in db_objs]
    
    def get_conflicting_bookings(
        self, 
        table_id: int, 
        booking_date: date, 
        booking_time: time
    ) -> List[Booking]:
        """Get bookings that conflict with given time slot (2-hour slot)"""
        # Calculate booking end time
        booking_start = datetime.combine(booking_date, booking_time)
        booking_end = booking_start + timedelta(hours=2)
        
        # Get all bookings for the table on the same date
        all_bookings = self.get_table_bookings(table_id, booking_date)
        
        conflicting_bookings = []
        for booking in all_bookings:
            # Calculate existing booking end time
            existing_start = datetime.combine(booking.date, booking.time)
            existing_end = existing_start + timedelta(hours=2)
            
            # Check for overlap
            if not (booking_end <= existing_start or booking_start >= existing_end):
                conflicting_bookings.append(booking)
        
        return conflicting_bookings
    
    def get_active_bookings(self) -> List[Booking]:
        """Get all active and future bookings"""
        today = date.today()
        db_objs = self.db.query(BookingModel).filter(
            and_(
                BookingModel.date >= today,
                BookingModel.status.in_(["pending", "confirmed"])
            )
        ).order_by(BookingModel.date, BookingModel.time).all()
        
        return [self._to_entity(obj) for obj in db_objs]
    
    def cancel_booking(self, booking_id: int) -> Optional[Booking]:
        """Cancel a booking"""
        db_obj = self.db.query(BookingModel).filter(BookingModel.id == booking_id).first()
        if not db_obj:
            return None
        
        from ...domain.entities.booking import BookingStatus
        db_obj.status = BookingStatus.CANCELLED
        db_obj.cancelled_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(db_obj)
        return self._to_entity(db_obj)
    
    def can_cancel_booking(self, booking_id: int) -> bool:
        """Check if booking can be cancelled (not less than 1 hour before)"""
        booking = self.get(booking_id)
        if not booking:
            return False
        
        booking_datetime = datetime.combine(booking.date, booking.time)
        deadline = booking_datetime - timedelta(hours=1)
        
        return datetime.now() < deadline
    
    def _to_entity(self, db_obj: BookingModel) -> Booking:
        """Convert SQLAlchemy model to domain entity"""
        return Booking(
            id=db_obj.id,
            user_id=db_obj.user_id,
            table_id=db_obj.table_id,
            date=db_obj.date,
            time=db_obj.time,
            status=db_obj.status,
            created_at=db_obj.created_at,
            updated_at=db_obj.updated_at,
            cancelled_at=db_obj.cancelled_at
        )
