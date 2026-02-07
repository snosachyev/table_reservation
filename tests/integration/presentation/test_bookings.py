"""Booking tests"""

from datetime import datetime, timedelta
from fastapi.testclient import TestClient


from datetime import datetime, timedelta


def test_create_booking(client, auth_headers, test_table):
    """Интеграционный тест создания резервации"""

    from datetime import datetime, date


    booking_data = {
        "table_id": test_table.id,
        "date": date.today().isoformat(),
        "time": "18:00:00",
        "hours": 2.0,

        "special_requests": "Window seat preferred"
    }

    response = client.post(
        "/api/v1/bookings/",
        json=booking_data,
        headers=auth_headers
    )

    assert response.status_code == 200
    data = response.json()
    assert data["table_id"] == booking_data["table_id"]
    assert data["status"] == "pending"
    assert "id" in data


def test_create_booking_conflict(client: TestClient, auth_headers, test_booking):
    """Test creating a booking that conflicts with existing one."""

    # 👇 гарантируем время в рабочем диапазоне
    from datetime import time
    test_booking.time = time(18, 0)

    booking_data = {
        "table_id": test_booking.table_id,
        "time": "18:00:00",
        "date": test_booking.date.isoformat(),
        "hours": 2.0,
        "status": "pending"
    }

    response = client.post(
        "/api/v1/bookings/",
        json=booking_data,
        headers=auth_headers
    )

    assert response.status_code == 400
    assert "already booked" in response.json()["detail"].lower()



def test_get_my_bookings(client: TestClient, auth_headers, test_booking):
    """Test getting current user's bookings."""
    response = client.get("/api/v1/bookings/my", headers=auth_headers)
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1
    assert any(r["id"] == test_booking.id for r in data)


def test_get_available_tables(client: TestClient, test_table):
    """Test getting available tables."""
    request_data = {
        "date": (datetime.utcnow() + timedelta(days=2)).date().isoformat()
    }
    
    response = client.post("/api/v1/bookings/available", json=request_data)
    
    assert response.status_code == 200
    data = response.json()
    assert "tables" in data
    assert len(data["tables"]) >= 1


def test_update_booking(client: TestClient, auth_headers, test_booking, db_session):
    """Test updating a booking."""

    from src.domain.entities.booking import BookingStatus
    update_data = {
        "status": BookingStatus.COMPLETED.value,
    }
    
    from datetime import datetime, timedelta

    # Устанавливаем дату и время брони через 2 часа от текущего UTC
    future_dt = datetime.utcnow() + timedelta(hours=2)
    test_booking.date = future_dt.date()
    test_booking.time = future_dt.time()
    db_session.commit()  # ⚠️ важно



    response = client.put(f"/api/v1/bookings/{test_booking.id}", json=update_data, headers=auth_headers)
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == update_data["status"]


def test_cancel_booking(client: TestClient, auth_headers, db_session, test_booking):
    """Test cancelling a booking that is cancellable."""
    from datetime import datetime, timedelta

    # Устанавливаем дату и время брони через 2 часа от текущего UTC
    future_dt = datetime.utcnow() + timedelta(hours=2)
    test_booking.date = future_dt.date()
    test_booking.time = future_dt.time()
    db_session.commit()  # ⚠️ важно

    response = client.delete(f"/api/v1/bookings/{test_booking.id}", headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "cancelled"



def test_get_booking_by_id(client: TestClient, auth_headers, test_booking):
    """Test getting booking by ID."""
    
    response = client.get(f"/api/v1/bookings/{test_booking.id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == test_booking.id


def test_get_booking_unauthorized(client: TestClient, test_booking):
    """Test getting booking without authentication."""
    response = client.get(f"/api/v1/bookings/{test_booking.id}")
    
    assert response.status_code == 403
