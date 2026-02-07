"""Table DTOs"""

from datetime import datetime, time
from typing import List, Optional
from pydantic import BaseModel


class TableCreateRequest(BaseModel):
    """Table creation request DTO"""
    table_number: str
    capacity: int
    min_capacity: int = 1
    location: Optional[str] = None
    features: Optional[List[str]] = None


class TableUpdateRequest(BaseModel):
    """Table update request DTO"""
    capacity: Optional[int] = None
    min_capacity: Optional[int] = None
    location: Optional[str] = None
    status: Optional[str] = None
    features: Optional[List[str]] = None


class TableResponse(BaseModel):
    """Table response DTO"""
    id: Optional[int] = None
    table_number: str
    capacity: int
    min_capacity: int
    location: Optional[str] = None
    status: str
    features: Optional[List[str]] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class TableAvailabilityRequest(BaseModel):
    """Table availability request DTO"""
    table_id: int
    date: datetime


class TableAvailabilityResponse(BaseModel):
    """Table availability response DTO"""
    table_id: int
    table_number: Optional[str] = None
    date: datetime
    available_times: Optional[List[time]] = None
    is_available: Optional[bool] = None
    capacity: Optional[int] = None
    booking_conflicts: Optional[List[dict]] = None


class DailyAvailabilityResponse(BaseModel):
    """Daily availability response DTO"""
    date: datetime
    tables: List[TableAvailabilityResponse]


class TableSearchRequest(BaseModel):
    """Table search request DTO"""
    capacity_min: Optional[int] = None
    capacity_max: Optional[int] = None
    location: Optional[str] = None
    features: Optional[List[str]] = None
    status: Optional[str] = None
    skip: int = 0
    limit: int = 100
