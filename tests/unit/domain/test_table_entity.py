import pytest

from src.domain.entities.table import Table


class TestTableEntity:
    """Unit tests for Table entity"""

    def test_create_table(self):
        """Should create table entity"""

        table = Table(
            id=1,
            table_number="T1",
            capacity=4,
            min_capacity=2,
            location="hall",
            features=["window"]
        )

        assert table.capacity == 4
        assert table.location == "hall"

    def test_capacity_validation_success(self):
        """Should validate capacity correctly"""

        table = Table(
            id=1,
            table_number="T1",
            capacity=6,
            min_capacity=2,
            location="hall",
            features=[]
        )


        assert table.can_accommodate(4) is True

    def test_capacity_validation_fail(self):
        """Should fail if guests exceed capacity"""

        table = Table(
            id=1,
            table_number="T1",
            capacity=4,
            min_capacity=2,
            location="hall",
            features=[]
        )

        assert table.can_accommodate(6) is False
