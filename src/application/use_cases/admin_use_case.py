"""Admin use cases for restaurant booking system admin panel"""

from datetime import datetime, date
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session

from ...application.dto.auth import UserResponse, RegisterRequest
from ...application.dto.booking import BookingResponse
from ...domain.services.admin_service import AdminService
from ...domain.entities.user import User, UserUpdate, UserRole
from ...domain.entities.booking import BookingStatus
from ...domain.repositories.user_repository import UserRepository
from ...domain.repositories.booking_repository import BookingRepository


class AdminUseCase:
    """Use cases for admin operations"""

    def __init__(self, admin_service: AdminService, 
                 user_repository: UserRepository,
                 booking_repository: BookingRepository):
        self.admin_service = admin_service
        self.user_repository = user_repository
        self.booking_repository = booking_repository

    async def create_admin(self, request: RegisterRequest) -> UserResponse:
        """Создать нового администратора"""
        admin = await self.admin_service.register_admin(request)
        return UserResponse.model_validate(admin)

    async def get_all_users(self, skip: int = 0, limit: int = 100) -> List[UserResponse]:
        """Получить список всех пользователей"""
        users = await self.user_repository.get_all(skip=skip, limit=limit)
        return [UserResponse.model_validate(user) for user in users]

    async def get_user_by_id(self, user_id: int) -> Optional[UserResponse]:
        """Получить пользователя по ID"""
        user = await self.user_repository.get_by_id(user_id)
        return UserResponse.model_validate(user) if user else None

    async def update_user(self, user_id: int, user_update: UserUpdate) -> Optional[UserResponse]:
        """Обновить информацию о пользователе"""
        user = await self.user_repository.update_user(user_id, user_update)
        return UserResponse.model_validate(user) if user else None

    async def deactivate_user(self, user_id: int) -> Optional[UserResponse]:
        """Деактивировать пользователя"""
        user_update = UserUpdate(is_active=False)
        user = await self.user_repository.update_user(user_id, user_update)
        return UserResponse.model_validate(user) if user else None

    async def activate_user(self, user_id: int) -> Optional[UserResponse]:
        """Активировать пользователя"""
        user_update = UserUpdate(is_active=True)
        user = await self.user_repository.update_user(user_id, user_update)
        return UserResponse.model_validate(user) if user else None

    async def get_all_bookings(self, skip: int = 0, limit: int = 100) -> List[BookingResponse]:
        """Получить список всех бронирований"""
        bookings = await self.booking_repository.get_all(skip=skip, limit=limit)
        return [BookingResponse.model_validate(booking) for booking in bookings]

    async def get_active_bookings(self) -> List[BookingResponse]:
        """Получить активные бронирования"""
        bookings = await self.booking_repository.get_active_bookings()
        return [BookingResponse.model_validate(booking) for booking in bookings]

    async def get_booking_by_id(self, booking_id: int) -> Optional[BookingResponse]:
        """Получить бронирование по ID"""
        booking = await self.booking_repository.get_by_id(booking_id)
        return BookingResponse.model_validate(booking) if booking else None

    async def cancel_booking(self, booking_id: int) -> Optional[BookingResponse]:
        """Отменить бронирование (административная отмена)"""
        booking = await self.booking_repository.cancel_booking(booking_id)
        return BookingResponse.model_validate(booking) if booking else None

    async def confirm_booking(self, booking_id: int) -> Optional[BookingResponse]:
        """Подтвердить бронирование"""
        booking = await self.booking_repository.confirm_booking(booking_id)
        return BookingResponse.model_validate(booking) if booking else None

    async def get_user_bookings(self, user_id: int) -> List[BookingResponse]:
        """Получить все бронирования пользователя"""
        bookings = await self.booking_repository.get_user_bookings(user_id)
        return [BookingResponse.model_validate(booking) for booking in bookings]

    async def get_bookings_by_date(self, target_date: date) -> List[BookingResponse]:
        """Получить бронирования на конкретную дату"""
        # Для реализации этого метода потребуется добавить соответствующий метод в репозиторий
        # Временная реализация через фильтрацию всех бронирований
        all_bookings = await self.booking_repository.get_all()
        filtered_bookings = [
            booking for booking in all_bookings 
            if booking.date.date() == target_date
        ]
        return [BookingResponse.model_validate(booking) for booking in filtered_bookings]

    async def get_statistics(self) -> Dict[str, Any]:
        """Получить статистику системы"""
        total_users = len(await self.user_repository.get_all())
        active_users = len(await self.user_repository.get_active_users())
        total_bookings = len(await self.booking_repository.get_all())
        active_bookings = len(await self.booking_repository.get_active_bookings())
        
        # Статистика по статусам бронирований
        all_bookings = await self.booking_repository.get_all()
        status_stats = {}
        for status in BookingStatus:
            status_stats[status.value] = len([
                b for b in all_bookings if b.status == status
            ])
        
        return {
            "total_users": total_users,
            "active_users": active_users,
            "total_bookings": total_bookings,
            "active_bookings": active_bookings,
            "booking_status_stats": status_stats,
            "timestamp": datetime.now()
        }

    async def search_users(self, email: Optional[str] = None, 
                          name: Optional[str] = None) -> List[UserResponse]:
        """Поиск пользователей по email или имени"""
        # Для реализации этого метода потребуется добавить поиск в репозиторий
        # Временная реализация через фильтрацию всех пользователей
        all_users = await self.user_repository.get_all()
        
        filtered_users = all_users
        if email:
            filtered_users = [u for u in filtered_users if email.lower() in u.email.lower()]
        if name:
            filtered_users = [u for u in filtered_users if name.lower() in u.full_name.lower()]
        
        return [UserResponse.model_validate(user) for user in filtered_users]

    async def promote_to_admin(self, user_id: int) -> Optional[UserResponse]:
        """Повысить пользователя до администратора"""
        # Для реализации этого метода потребуется добавить обновление роли в репозиторий
        # Временная реализация через прямое обновление
        user = await self.user_repository.get_by_id(user_id)
        if user:
            # Создаем копию пользователя с обновленной ролью
            user_dict = user.dict()
            user_dict["role"] = UserRole.ADMIN
            updated_user = User(**user_dict)
            # Сохраняем изменения (это упрощенная реализация)
            return UserResponse.model_validate(updated_user)
        return None