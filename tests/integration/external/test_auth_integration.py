"""
Integration test: Auth service via nginx mock
"""

import requests
import os


AUTH_BASE_URL = os.getenv("AUTH_BASE_URL", "http://mock-auth")


def test_auth_login_contract():
    """
    Проверяет контракт интеграции с Auth-service.

    Мы не тестируем бизнес-логику логина —
    только то, что внешний сервис отвечает
    в ожидаемом формате.
    """

    response = requests.post(
        f"{AUTH_BASE_URL}/auth/login",
        json={
            "email": "test@example.com",
            "password": "password"
        },
        timeout=5
    )

    assert response.status_code == 200

    data = response.json()

    # Контракт ответа
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["expires_in"] == 3600

    # Проверяем что это именно mock
    assert data["access_token"] == "mock-jwt-token-12345"
