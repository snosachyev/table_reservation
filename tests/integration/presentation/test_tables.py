"""Table management tests"""

import pytest
from fastapi.testclient import TestClient


def test_create_table(client: TestClient, auth_headers):
    """Test creating a table (admin only)."""
    table_data = {
        "table_number": "T2",
        "capacity": 6,
        "min_capacity": 2,
        "location": "terrace",
        "features": ["outdoor", "heated"]
    }
    
    response = client.post("/api/v1/tables/", json=table_data, headers=auth_headers)
    
    # This should fail for regular user
    if response.status_code == 403:
        assert "Not enough permissions" in response.json()["detail"]
    else:
        # If user is admin, table should be created
        assert response.status_code == 200
        data = response.json()
        assert data["table_number"] == table_data["table_number"]
        assert data["capacity"] == table_data["capacity"]


def test_get_tables(client: TestClient):
    """Test getting all tables."""
    response = client.get("/api/v1/tables/")
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_get_table_by_id(client: TestClient, test_table):
    """Test getting table by ID."""
    response = client.get(f"/api/v1/tables/{test_table.id}")
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_table.id
    assert data["table_number"] == test_table.table_number


def test_get_tables_by_capacity(client: TestClient, test_table):
    """Test getting tables by capacity."""
    response = client.get(f"/api/v1/tables/capacity/{test_table.capacity}")
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert all(table["capacity"] >= test_table.capacity for table in data)


def test_get_tables_by_location(client: TestClient, test_table):
    """Test getting tables by location."""
    response = client.get(f"/api/v1/tables/location/{test_table.location}")
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert all(table["location"] == test_table.location for table in data)


def test_get_table_availability(client: TestClient, test_table):
    """Test getting table availability."""
    from datetime import datetime, timedelta
    
    request_data = {
        "table_id": test_table.id,
        "date": (datetime.utcnow() + timedelta(days=1)).isoformat()
    }
    
    response = client.post(f"/api/v1/tables/{test_table.id}/availability", json=request_data)
    
    assert response.status_code == 200
    data = response.json()
    assert "available_times" in data or "is_available" in data


def test_update_table(client: TestClient, auth_headers, test_table):
    """Test updating table information (admin only)."""
    update_data = {
        "capacity": 5,
        "location": "updated_location"
    }
    
    response = client.put(f"/api/v1/tables/{test_table.id}", json=update_data, headers=auth_headers)
    
    # This should fail for regular user
    if response.status_code == 403:
        assert "Not enough permissions" in response.json()["detail"]
    else:
        # If user is admin, table should be updated
        assert response.status_code == 200
        data = response.json()
        assert data["capacity"] == update_data["capacity"]


def test_delete_table(client: TestClient, auth_headers, test_table):
    """Test deleting a table (admin only)."""
    response = client.delete(f"/api/v1/tables/{test_table.id}", headers=auth_headers)
    
    # This should fail for regular user
    if response.status_code == 403:
        assert "Not enough permissions" in response.json()["detail"]
    else:
        # If user is admin, table should be deleted
        assert response.status_code == 200
        assert "deleted successfully" in response.json()["message"]


def test_delete_table(client: TestClient, auth_admin_headers, test_table):
    """Интеграционный тест: удаление таблицы (требуются права ADMIN)"""
    # Удаляем таблицу через реальный DELETE endpoint
    response = client.delete(
        f"/api/v1/tables/{test_table.id}",
        headers=auth_admin_headers
    )

    assert response.status_code == 200, response.json()
    data = response.json()
    assert "deleted successfully" in data["message"]

    # Проверяем, что таблицы больше нет в базе
    get_response = client.get(f"/api/v1/tables/{test_table.id}", headers=auth_admin_headers)
    assert get_response.status_code == 404
