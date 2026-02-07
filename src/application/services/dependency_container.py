"""Dependency injection container"""

from sqlalchemy.orm import Session
from ...domain.services.auth_service import AuthService
from ...domain.services.booking_service import BookingService
from ...domain.services.table_service import TableService
from ...infrastructure.repositories.user_repository import SQLAlchemyUserRepository
from ...infrastructure.repositories.table_repository import SQLAlchemyTableRepository
from ...infrastructure.repositories.booking_repository import SQLAlchemyBookingRepository
from ...infrastructure.config.settings import get_settings


class DependencyContainer:
    """Dependency injection container for application services"""
    
    def __init__(self, db: Session):
        self.db = db
        self.settings = get_settings()
        
        # Initialize repositories
        self._user_repository = None
        self._table_repository = None
        self._booking_repository = None
        
        # Initialize domain services
        self._auth_service = None
        self._table_service = None
        self._booking_service = None
        
        # Initialize use cases
        self._auth_use_case = None
        self._table_use_case = None
        self._booking_use_case = None
    
    @property
    def user_repository(self) -> SQLAlchemyUserRepository:
        """Get user repository instance"""
        if self._user_repository is None:
            self._user_repository = SQLAlchemyUserRepository(self.db)
        return self._user_repository
    
    @property
    def table_repository(self) -> SQLAlchemyTableRepository:
        """Get table repository instance"""
        if self._table_repository is None:
            self._table_repository = SQLAlchemyTableRepository(self.db)
        return self._table_repository
    
    @property
    def booking_repository(self) -> SQLAlchemyBookingRepository:
        """Get booking repository instance"""
        if self._booking_repository is None:
            self._booking_repository = SQLAlchemyBookingRepository(self.db)
        return self._booking_repository
    
    @property
    def auth_service(self) -> AuthService:
        """Get auth service instance"""
        if self._auth_service is None:
            self._auth_service = AuthService(
                self.user_repository, 
                self.settings.secret_key
            )
        return self._auth_service
    
    @property
    def table_service(self) -> TableService:
        """Get table service instance"""
        if self._table_service is None:
            self._table_service = TableService(
                self.table_repository,
                self.booking_repository
            )
        return self._table_service
    
    @property
    def booking_service(self) -> BookingService:
        """Get booking service instance"""
        if self._booking_service is None:
            self._booking_service = BookingService(
                self.booking_repository,
                self.table_repository
            )
        return self._booking_service
    
    @property
    def auth_use_case(self):
        """Get auth use case instance"""
        if self._auth_use_case is None:
            from ..use_cases.auth_use_case import AuthUseCase
            self._auth_use_case = AuthUseCase(self.auth_service)
        return self._auth_use_case
    
    @property
    def table_use_case(self):
        """Get table use case instance"""
        if self._table_use_case is None:
            from ..use_cases.table_use_case import TableUseCase
            self._table_use_case = TableUseCase(self.table_service)
        return self._table_use_case
    
    @property
    def booking_use_case(self):
        """Get booking use case instance"""
        if self._booking_use_case is None:
            from ..use_cases.booking_use_case import BookingUseCase
            self._booking_use_case = BookingUseCase(
                self.booking_service,
                self.table_service
            )
        return self._booking_use_case
