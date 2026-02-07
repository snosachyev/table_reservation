"""Smoke tests for authentication service"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, Mock
from uuid import uuid4

from src.main import create_application


class TestAuthBasic:
    """Basic authentication tests"""
    
    def test_auth_health_endpoint(self):
        """Test auth health endpoint"""
        app = create_application()
        client = TestClient(app)
        
        response = client.get("/api/v1/auth/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "auth-service"
    
    def test_user_registration_basic(self, client):
        """Test basic user registration"""
        # Create mocks
        mock_auth_use_case = AsyncMock()
        
        # Create real response object
        from src.application.dto.auth import UserResponse

        from datetime import datetime
  
        mock_response = UserResponse(
            id=1,
            email="test@example.com",
            full_name="Test User",
            phone_number=None,
            role="user",
            is_active=True,
            created_at=datetime(2024, 1, 1)
        )
        # Create AsyncMock with return value for async method
        mock_auth_use_case.register = AsyncMock(return_value=mock_response)
        
        # Import the actual dependency functions
        from src.presentation.api.auth import get_auth_use_case
        
        client.app.dependency_overrides[get_auth_use_case] = lambda: mock_auth_use_case
        
        user_data = {
            "email": "test@example.com",
            #"username": "testuser",
            "password": "securepassword123",
            "full_name": "Test User"
        }
        
        response = client.post("/api/v1/auth/register", json=user_data)
        
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == mock_response.email
        assert data["full_name"] == mock_response.full_name
        assert data["full_name"] == mock_response.full_name
        
        # Verify mock was called
        mock_auth_use_case.register.assert_called_once()
    
    def test_user_login_basic(self, client):
        """Test basic user login"""
        # Create mocks
        # Мок use case
        mock_auth_use_case = AsyncMock()
        mock_auth_use_case.login = AsyncMock()

        # Реальный DTO
        from datetime import datetime
        from src.application.dto.auth import LoginResponse, UserResponse

        mock_user = UserResponse(
            id=1,
            email="test@example.com",
            full_name="Test User",
            role="user",
            is_active=True,
            created_at=datetime(2024,1,1),
            updated_at=datetime(2024,1,1),
            last_login=None,
            user_metadata={}
        )

        mock_response = LoginResponse(
            access_token="mock_token",
            token_type="bearer",
            user=mock_user,
            expires_in=3600,
            refresh_token="mock_refresh"
        )

        mock_auth_use_case.login.return_value = mock_response

        # override
        from src.presentation.api.auth import get_auth_use_case
        client.app.dependency_overrides[get_auth_use_case] = lambda: mock_auth_use_case



    def test_get_current_user_basic(self):
        """Test getting current user info"""
        # Мокируем use case
        mock_auth_use_case = AsyncMock()
        mock_auth_use_case.get_current_user = AsyncMock()

        from src.application.dto.auth import UserResponse
        mock_response = UserResponse(
            id=1,
            email="test@example.com",
            full_name="Test User",
            role="user",
            is_active=True,
            created_at="2024-01-01T00:00:00",
            updated_at="2024-01-01T00:00:00",
            last_login="2024-01-01T12:00:00",
            user_metadata={}
        )

        mock_auth_use_case.get_current_user.return_value = mock_response

        # Создаём app
        app = create_application()
        from src.presentation.api.auth import get_auth_use_case

        # Override только use case
        app.dependency_overrides[get_auth_use_case] = lambda: mock_auth_use_case

        client = TestClient(app)

        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer mock_token"}
        )

        assert response.status_code == 200
        data = response.json()
        assert data["email"] == mock_response.email
        assert data["full_name"] == mock_response.full_name
        assert data["role"] == mock_response.role

        # use case реально вызван
        mock_auth_use_case.get_current_user.assert_called_once()

    


class TestAuthErrorHandling:
    """Test authentication error handling"""
    
    def test_invalid_login_credentials(self):
        """Test login with invalid credentials"""
        # Create mocks
        mock_auth_use_case = AsyncMock()
        mock_auth_use_case.login = AsyncMock()
        mock_auth_use_case.login.side_effect = ValueError("Invalid credentials")
        mock_tracing_service = AsyncMock()
        mock_tracing_service.trace_operation = AsyncMock()
        mock_tracing_service.trace_operation.return_value.__aenter__ = AsyncMock()
        mock_tracing_service.trace_operation.return_value.__aexit__ = AsyncMock()
        
        # Create app and override dependencies
        app = create_application()
        
        # Import the actual dependency functions
        from src.presentation.api.auth import get_auth_use_case
        
        app.dependency_overrides[get_auth_use_case] = lambda: mock_auth_use_case
        # app.dependency_overrides[get_tracing_service] = lambda: mock_tracing_service
        
        # Create client and test
        client = TestClient(app)
        
        login_data = {
            "email": "test@example.com",
            "password": "wrongpassword"
        }
        
        response = client.post("/api/v1/auth/login", json=login_data)
        
        assert response.status_code == 401
        data = response.json()
        assert "detail" in data
        assert data["detail"] == "Invalid credentials"
    

    def test_duplicate_email_registration(self, client, test_existing_user):

        user_data = {
            "email": test_existing_user.email,
            "full_name": test_existing_user.full_name,
            "password": "securepassword123"
        }

        response = client.post(
            "/api/v1/auth/register",
            json=user_data
        )

        assert response.status_code == 400



if __name__ == "__main__":
    pytest.main([__file__, "-v"])
