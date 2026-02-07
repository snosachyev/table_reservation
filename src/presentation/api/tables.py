"""Tables API endpoints"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ...infrastructure.database.session import get_db
from ...application.use_cases.table_use_case import TableUseCase
from ...application.dto.table import (
    TableCreateRequest,
    TableResponse,
    TableUpdateRequest,
    TableAvailabilityRequest,
    TableAvailabilityResponse
)
from ...domain.services.table_service import TableService
from ...infrastructure.repositories.table_repository import SQLAlchemyTableRepository
from ...infrastructure.repositories.booking_repository import SQLAlchemyBookingRepository
from .auth import get_current_user, UserResponse

router = APIRouter()

def get_table_use_case(db: Session = Depends(get_db)) -> TableUseCase:
    """Get table use case instance"""
    table_repo = SQLAlchemyTableRepository(db)
    booking_repo = SQLAlchemyBookingRepository(db)
    table_service = TableService(table_repo, booking_repo)
    return TableUseCase(table_service)

@router.post("/", response_model=TableResponse)
async def create_table(
    table_data: TableCreateRequest,
    current_user: UserResponse = Depends(get_current_user),
    table_use_case: TableUseCase = Depends(get_table_use_case)
):
    """Create a new table (admin only)"""
    if current_user.role not in ["admin", "manager"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    try:
        return await table_use_case.create_table(table_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get("/", response_model=List[TableResponse])
async def get_tables(
    skip: int = 0,
    limit: int = 100,
    table_use_case: TableUseCase = Depends(get_table_use_case)
):
    """Get all tables"""
    return await table_use_case.get_all_tables(skip, limit)

@router.get("/{table_id}", response_model=TableResponse)
async def get_table(
    table_id: int,
    table_use_case: TableUseCase = Depends(get_table_use_case)
):
    """Get table by ID"""
    table = await table_use_case.get_table(table_id)
    if not table:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Table not found"
        )
    return table

@router.put("/{table_id}", response_model=TableResponse)
async def update_table(
    table_id: int,
    table_data: TableUpdateRequest,
    current_user: UserResponse = Depends(get_current_user),
    table_use_case: TableUseCase = Depends(get_table_use_case)
):
    """Update table information (admin only)"""
    if current_user.role not in ["admin", "manager"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    table = await table_use_case.update_table(table_id, table_data)
    if not table:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Table not found"
        )
    return table

@router.delete("/{table_id}")
async def delete_table(
    table_id: int,
    current_user: UserResponse = Depends(get_current_user),
    table_use_case: TableUseCase = Depends(get_table_use_case)
):
    """Delete a table (admin only)"""
    if current_user.role not in ["admin", "manager"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    
    success = await table_use_case.delete_table(table_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Table not found"
        )
    return {"message": "Table deleted successfully"}

@router.get("/capacity/{party_size}", response_model=List[TableResponse])
async def get_tables_by_capacity(
    party_size: int,
    table_use_case: TableUseCase = Depends(get_table_use_case)
):
    """Get tables that can accommodate the party size"""
    return await table_use_case.get_tables_by_capacity(party_size)

@router.get("/location/{location}", response_model=List[TableResponse])
async def get_tables_by_location(
    location: str,
    table_use_case: TableUseCase = Depends(get_table_use_case)
):
    """Get tables by location"""
    return await table_use_case.get_tables_by_location(location)

@router.post("/{table_id}/availability", response_model=TableAvailabilityResponse)
async def get_table_availability(
    table_id: int,
    request: TableAvailabilityRequest,
    table_use_case: TableUseCase = Depends(get_table_use_case)
):
    """Get available time slots for a table on specific date"""
    return await table_use_case.get_table_availability(request)
