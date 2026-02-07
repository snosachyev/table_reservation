"""Available tables API endpoint"""

from datetime import date
from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from ...infrastructure.database.session import get_db
from ...application.use_cases.booking_use_case import BookingUseCase
from ...application.dto.booking import AvailableTablesRequest
from ...domain.services.booking_service import BookingService
from ...domain.services.table_service import TableService
from ...infrastructure.repositories.booking_repository import SQLAlchemyBookingRepository
from ...infrastructure.repositories.table_repository import SQLAlchemyTableRepository

router = APIRouter()

def get_booking_use_case(db: Session = Depends(get_db)) -> BookingUseCase:
    """Get booking use case instance"""
    booking_repo = SQLAlchemyBookingRepository(db)
    table_repo = SQLAlchemyTableRepository(db)
    booking_service = BookingService(booking_repo, table_repo)
    table_service = TableService(table_repo, booking_repo)
    return BookingUseCase(booking_service, table_service)

@router.get("/available", response_model=List[dict])
async def get_available_tables(
    booking_date: date = Query(..., description="Date to check availability for"),
    booking_use_case: BookingUseCase = Depends(get_booking_use_case)
):
    """Get available tables for booking on selected date and time"""
    request = AvailableTablesRequest(date=booking_date)
    return await booking_use_case.get_available_tables(request)
