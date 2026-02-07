from unittest.mock import AsyncMock, Mock
import pytest

from src.application.use_cases.auth_use_case import AuthUseCase
from src.application.dto.auth import LoginRequest

@pytest.mark.asyncio
async def test_login_success():
    # Мокаем auth_service
    auth_service = AsyncMock()

    # Мокаем пользователя
    user = AsyncMock()
    user.id = 1
    user.email = "test@test.com"
    user.full_name = "Test User"
    user.phone_number = "1234567890"
    user.role = "user"
    user.is_active = True

    # authenticate_user — асинхронный
    auth_service.authenticate_user.return_value = user

    # create_access_token — синхронный, возвращает строку
    
    auth_service.create_access_token = Mock(return_value="token")

    use_case = AuthUseCase(auth_service)

    # Входной запрос
    request = LoginRequest(email="test@test.com", password="123")

    result = await use_case.login(request)

    # Проверка
    assert result.access_token == "token"
    assert result.user.email == "test@test.com"
