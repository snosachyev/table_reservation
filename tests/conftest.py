"""Pytest configuration and fixtures"""

import pytest
from unittest.mock import Mock, AsyncMock
import asyncio

from src.infrastructure.config.test_settings import get_test_settings

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.infrastructure.database.base import CustomBase
from src.infrastructure.database.models import User, Table, Booking
from src.domain.entities.user import UserRole
from src.presentation.api.auth import get_auth_use_case

from src.main import create_application
import psycopg2
import redis


settings = get_test_settings()

# Создаем движок
engine = create_engine(settings.database_url)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)



@pytest.fixture(scope="function")
def db_session():
    """Свежая сессия БД для каждого теста с rollback"""
    CustomBase.metadata.create_all(bind=engine)
    connection = engine.connect()
    transaction = connection.begin()
    session = TestingSessionLocal(bind=connection)
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def pg_conn():
    conn = psycopg2.connect(settings.database_url)
    yield conn
    conn.close()


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def redis_conn():
    r = redis.Redis.from_url(settings.redis_url)
    yield r
    r.close()


@pytest.fixture(scope="function")
def client(db_session):
    """Create a test client with database dependency override."""

    from src.infrastructure.database.session import get_db
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    app = create_application()

    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()



from src.domain.services.password import pwd_context

@pytest.fixture
def test_user(db_session):
    """Создаём тестового пользователя с реальным хэшем"""
    password = "testpassword"
    hashed_password = pwd_context.hash(password)

    user = User(
        email="testuser@example.com",
        full_name="Test User",
        password_hash=hashed_password,
        role=UserRole.CUSTOMER,
        is_active=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def test_existing_user(db_session):
    """Создаём тестового пользователя с реальным хэшем"""
    password = "testpassword"
    hashed_password = pwd_context.hash(password)

    user = User(
        email="existing@example.com",
        full_name="newuser",
        password_hash=hashed_password,
        role=UserRole.CUSTOMER,
        is_active=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def test_admin(db_session):
    """Создаём тестового пользователя с реальным хэшем"""
    password = "testpassword"
    hashed_password = pwd_context.hash(password)

    user = User(
        email="admin_test@example.com",
        full_name="Test Admin",
        password_hash=hashed_password,
        role=UserRole.ADMIN,
        is_active=True
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def test_table(db_session):
    """Create a test table."""
    table = Table(
        table_number="T1",
        capacity=4,
        min_capacity=1,
        location="main",
        status="available",
        features=["window_view"]
    )
    db_session.add(table)
    db_session.commit()
    db_session.refresh(table)
    return table


@pytest.fixture
def test_booking(db_session, test_user, test_table):
    from datetime import datetime, date
    booking = Booking(
        user_id=test_user.id,  # 👈 Важно, чтобы совпадало с current_user
        table_id=test_table.id,
        date=date.today(),
        time="18:00:00",
        status="pending"
    )
    db_session.add(booking)
    db_session.commit()
    return booking


@pytest.fixture
def auth_headers1(client):
    app = create_application()

    # Создаём мок AuthUseCase
    mock_auth_use_case = Mock()
    mock_auth_use_case.login = AsyncMock()
    mock_auth_use_case.login.return_value = {
        "access_token": "mocked_token",
        "token_type": "bearer",
        "expires_in": 1800,
        "refresh_token": "mocked_refresh_token"
    }

    # Подменяем зависимость
    app.dependency_overrides[get_auth_use_case] = lambda: mock_auth_use_case

    # Client
    client = TestClient(app)

    # Просто возвращаем хедеры с токеном
    return {"Authorization": f"Bearer mocked_token"}


@pytest.fixture
def auth_headers1(client, test_user):
    from src.presentation.api.auth import get_auth_use_case

    mock_auth_use_case = Mock()
    mock_auth_use_case.get_current_user = AsyncMock()

    # ❗ Возвращаем Того же пользователя, что test_user (тот, что создает бронь)
    mock_auth_use_case.get_current_user.return_value = test_user

    client.app.dependency_overrides[get_auth_use_case] = lambda: mock_auth_use_case

    return {"Authorization": "Bearer mocked_token"}


@pytest.fixture
def auth_headers(client, test_user):
    from src.presentation.api.auth import get_auth_use_case
    from src.application.dto.auth import UserResponse

    mock_auth_use_case = Mock()
    mock_auth_use_case.get_current_user = AsyncMock()

    mock_auth_use_case.get_current_user.return_value = UserResponse(
        id=test_user.id,
        email=test_user.email,
        full_name=test_user.full_name,
        role=test_user.role.value,
        is_active=test_user.is_active
    )

    client.app.dependency_overrides[get_auth_use_case] = \
        lambda: mock_auth_use_case

    return {"Authorization": "Bearer mocked_token"}



@pytest.fixture
def auth_admin_headers(client, test_admin):
    """Получаем реальный JWT для тестового пользователя"""
    login_data = {
        "email": test_admin.email,
        "password": "testpassword"
    }
    response = client.post("/api/v1/auth/login", json=login_data)
    assert response.status_code == 200, f"Login failed: {response.json()}"
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
