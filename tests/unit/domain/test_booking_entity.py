import pytest
from datetime import date, time, timedelta, datetime

from src.domain.entities.booking import Booking


class TestBookingEntity:
    """Unit tests for Booking entity"""

    def test_create_booking_entity(self):
        """Should create booking entity successfully"""

        booking = Booking(
            id=1,
            table_id=10,
            user_id=5,
            date=date.today(),
            time=time(18, 0),
            status="pending"
        )

        assert booking.table_id == 10
        assert booking.status == "pending"

    def test_booking_duration_calculation(self):
        """Should calculate end time correctly"""

        booking = Booking(
            id=1,
            table_id=1,
            user_id=1,
            date=date.today(),
            time=time(18, 0),
            hours=2.0,
            status="pending"
        )

        end_time = booking.get_end_time()

        assert end_time.hour == 20
        assert end_time.minute == 0

    def test_booking_overlap_true(self):
        """Should detect overlapping bookings"""

        b1 = Booking(
            id=1,
            table_id=1,
            user_id=1,
            date=date.today(),
            time=time(18, 0),
            hours=2.0,
            status="pending"
        )

        b2 = Booking(
            id=2,
            table_id=1,
            user_id=2,
            date=date.today(),
            time=time(19, 0),
            hours=2.0,
            status="pending"
        )

        assert b1.overlaps_with(b2) is True

    def test_booking_overlap_false(self):
        """Should detect non-overlapping bookings"""

        b1 = Booking(
            id=1,
            table_id=1,
            user_id=1,
            date=date.today(),
            time=time(18, 0),
            hours=2.0,
            status="pending"
        )

        b2 = Booking(
            id=2,
            table_id=1,
            user_id=2,
            date=date.today(),
            time=time(21, 0),
            hours=2.0,
            status="pending"
        )

        assert b1.overlaps_with(b2) is False
