"""Bookings API endpoints"""

from datetime import date, time
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ...infrastructure.database.session import get_db
from ...application.use_cases.booking_use_case import BookingUseCase
from ...application.dto.booking import (
    BookingCreateRequest,
    BookingResponse,
    BookingUpdateRequest,
    AvailableTablesRequest,
    AvailableTableResponse
)
from ...domain.services.booking_service import BookingService
from ...domain.services.table_service import TableService
from ...infrastructure.repositories.booking_repository import SQLAlchemyBookingRepository
from ...infrastructure.repositories.table_repository import SQLAlchemyTableRepository
from .auth import get_current_user, UserResponse


router = APIRouter()

def get_booking_use_case(db: Session = Depends(get_db)) -> BookingUseCase:
    """Get booking use case instance"""
    booking_repo = SQLAlchemyBookingRepository(db)
    table_repo = SQLAlchemyTableRepository(db)
    booking_service = BookingService(booking_repo, table_repo)
    table_service = TableService(table_repo, booking_repo)
    return BookingUseCase(booking_service, table_service)

@router.post("/", response_model=BookingResponse)
async def create_booking(
    booking_data: BookingCreateRequest,
    current_user: UserResponse = Depends(get_current_user),
    booking_use_case: BookingUseCase = Depends(get_booking_use_case)
):
    """Create a new booking"""
    try:
        return await booking_use_case.create_booking(booking_data, current_user.id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get("/my", response_model=List[BookingResponse])
async def get_my_bookings(
    current_user: UserResponse = Depends(get_current_user),
    booking_use_case: BookingUseCase = Depends(get_booking_use_case)
):
    """Get current user's active and future bookings"""
    return await booking_use_case.get_my_bookings(current_user.id, include_past=False)


@router.post("/available", response_model=AvailableTableResponse)
async def get_available_tables(
    request: AvailableTablesRequest,
    booking_use_case: BookingUseCase = Depends(get_booking_use_case)
):
    tables_list = await booking_use_case.get_available_tables(request)
    return AvailableTableResponse(tables=tables_list)  # <-- оборачиваем список в объект



@router.get("/{booking_id}", response_model=BookingResponse)
async def get_booking(
    booking_id: int,
    current_user: UserResponse = Depends(get_current_user),
    booking_use_case: BookingUseCase = Depends(get_booking_use_case)
):
    """Get booking by ID"""
    booking = await booking_use_case.get_booking_details(booking_id)
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Booking not found"
        )
    
    # Check if user owns this booking or is admin
    if booking.user_id != current_user.id and current_user.role not in ["admin", "manager"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    return booking


@router.put("/{booking_id}", response_model=BookingResponse)
async def update_booking(
    booking_id: int,
    booking_data: BookingUpdateRequest,
    current_user: UserResponse = Depends(get_current_user),
    booking_use_case: BookingUseCase = Depends(get_booking_use_case)
):
    """Update an existing booking"""
    try:
        user_id = current_user.id if current_user.role == "customer" else None
        booking = await booking_use_case.update_booking(
            booking_id, booking_data, user_id
        )
        if not booking:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Booking not found"
            )
        return booking
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.patch("/{booking_id}", response_model=BookingResponse)
async def update_booking(
    booking_id: int,
    booking_data: BookingUpdateRequest,
    current_user: UserResponse = Depends(get_current_user),
    booking_use_case: BookingUseCase = Depends(get_booking_use_case)
):
    """Update an existing booking time"""
    try:
        booking = await booking_use_case.update_booking(
            booking_id, booking_data, current_user.id
        )
        if not booking:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Booking not found"
            )
        return booking
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.delete("/{booking_id}", response_model=BookingResponse)
async def cancel_booking(
    booking_id: int,
    current_user: UserResponse = Depends(get_current_user),
    booking_use_case: BookingUseCase = Depends(get_booking_use_case)
):
    """Cancel a booking"""
    try:
        booking = await booking_use_case.cancel_booking(booking_id, current_user.id)
        if not booking:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Booking not found"
            )
        return booking
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
