"""Table entity for restaurant booking system"""

from datetime import datetime, time
from typing import Optional
from pydantic import BaseModel, ConfigDict
from enum import Enum


class TableStatus(str, Enum):
    AVAILABLE = "available"
    RESERVED = "reserved"
    OCCUPIED = "occupied"
    MAINTENANCE = "maintenance"


class Table(BaseModel):
    """Restaurant table entity"""
    
    id: Optional[int] = None
    table_number: str
    capacity: int
    min_capacity: int = 1
    location: Optional[str] = None  # e.g., "terrace", "indoor", "private_room"
    status: TableStatus = TableStatus.AVAILABLE
    features: Optional[list[str]] = None  # e.g., ["window_view", "accessible"]
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    # ✅ Pydantic v2 config
    model_config = ConfigDict(
        from_attributes=True,
        protected_namespaces=()  # разрешает любые поля, включая model_*
    )

    def can_accommodate(self, guests: int) -> bool:
        return self.min_capacity <= guests <= self.capacity


class TableCreate(BaseModel):
    """Table creation DTO"""
    table_number: str
    capacity: int
    min_capacity: int = 1
    location: Optional[str] = None
    features: Optional[list[str]] = None


class TableUpdate(BaseModel):
    """Table update DTO"""
    capacity: Optional[int] = None
    min_capacity: Optional[int] = None
    location: Optional[str] = None
    status: Optional[TableStatus] = None
    features: Optional[list[str]] = None


class TableAvailability(BaseModel):
    """Table availability for specific time slot"""
    table_id: int
    table_number: str
    capacity: int
    is_available: bool
    booking_conflicts: list[dict] = []
