"""Domain repositories for restaurant booking system"""

from .base import BaseRepository
from .user_repository import UserRepository
from .table_repository import TableRepository
from .booking_repository import BookingRepository

__all__ = [
    "BaseRepository",
    "UserRepository", 
    "TableRepository",
    "BookingRepository"
]
