import pytest
from unittest.mock import AsyncMock, Mock

from src.application.use_cases.auth_use_case import AuthUseCase
from src.infrastructure.database.models import User
from src.application.dto.auth import LoginRequest, RegisterRequest


class TestAuthUseCase:
    """Unit tests for Auth use case"""

    @pytest.mark.asyncio
    async def test_register_user_success(self):
        auth_service = AsyncMock()
        use_case = AuthUseCase(auth_service=auth_service)

        # Заглушка, что пользователь с таким email ещё не существует
        auth_service.get_by_email.return_value = None

        # Мокаем результат создания пользователя
        user_mock = AsyncMock()
        user_mock.id = 1
        user_mock.email = "test@test.com"
        user_mock.full_name = "Test"
        user_mock.phone_number = None
        user_mock.role = "user"
        user_mock.is_active = True
        auth_service.register_user.return_value = user_mock

        request = RegisterRequest(
            email="test@test.com",
            password="123456",
            full_name="Test"
        )

        result = await use_case.register(request)

        assert result.email == "test@test.com"
        assert result.id == 1


    @pytest.mark.asyncio
    async def test_login_success(self):
        auth_service = AsyncMock()

        # Мокаем пользователя
        user = AsyncMock()
        user.id = 1
        user.email = "test@test.com"
        user.full_name = "Test User"
        user.phone_number = "1234567890"
        user.role = "user"
        user.is_active = True

        auth_service.authenticate_user.return_value = user

        # Мокаем токен как обычную строку
        auth_service.create_access_token = Mock(return_value="token")

        use_case = AuthUseCase(auth_service)

        request = LoginRequest(email="test@test.com", password="123")
        result = await use_case.login(request)

        assert result.access_token == "token"
