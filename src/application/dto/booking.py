"""Booking DTOs"""

from datetime import date, time, datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict


class BookingCreateRequest(BaseModel):
    """Booking creation request DTO"""
    table_id: int
    date: date
    time: time


class BookingUpdateRequest(BaseModel):
    """Booking update request DTO"""
    date: Optional[date] = None
    time: Optional[time] = None
    status: Optional[str] = None


class BookingResponse(BaseModel):
    """Booking response DTO"""
    id: Optional[int] = None
    user_id: int
    table_id: int
    table_number: Optional[str] = None
    date: date
    time: time
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    
    model_config = ConfigDict(
        from_attributes=True,
        protected_namespaces=()  # разрешает любые поля, включая model_*
    )


class AvailableTablesRequest(BaseModel):
    """Available tables request DTO"""
    date: date


class TableAvailability(BaseModel):
    table_id: int
    table_number: str
    capacity: int
    available_slots: List[str]  # ISO format time strings


class AvailableTableResponse(BaseModel):
    tables: List[TableAvailability]  # <-- список столов внутри ключа "tables"
