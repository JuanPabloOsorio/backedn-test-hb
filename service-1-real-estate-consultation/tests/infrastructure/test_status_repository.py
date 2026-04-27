"""Tests for status repository."""

import unittest
from unittest.mock import MagicMock

from app.infrastructure.database.models import StatusDB
from app.infrastructure.database.repositories import StatusRepository


class StatusRepositoryTests(unittest.TestCase):
    """Test suite for StatusRepository."""

    def setUp(self) -> None:
        """Set up test fixtures."""
        self.mock_session = MagicMock()
        self.repository = StatusRepository(self.mock_session)

    def test_get_by_id_returns_status(self) -> None:
        """Test getting a status by ID."""
        status_db = StatusDB(id=1, name="en_venta", label="En venta")
        
        mock_exec = MagicMock()
        mock_exec.first.return_value = status_db
        self.mock_session.exec.return_value = mock_exec

        result = self.repository.get_by_id(1)

        self.assertIsInstance(result, StatusDB)
        self.assertEqual(result.id, 1)
        self.assertEqual(result.name, "en_venta")

    def test_get_by_id_returns_none_when_not_found(self) -> None:
        """Test getting a status by ID when not found."""
        mock_exec = MagicMock()
        mock_exec.first.return_value = None
        self.mock_session.exec.return_value = mock_exec

        result = self.repository.get_by_id(999)

        self.assertIsNone(result)

    def test_get_all_returns_statuses(self) -> None:
        """Test getting all statuses."""
        statuses = [
            StatusDB(id=1, name="en_venta", label="En venta"),
            StatusDB(id=2, name="vendido", label="Vendido"),
            StatusDB(id=3, name="alquilado", label="Alquilado"),
        ]
        
        mock_exec = MagicMock()
        mock_exec.all.return_value = statuses
        self.mock_session.exec.return_value = mock_exec

        result = self.repository.get_all()

        self.assertEqual(len(result), 3)
        self.assertEqual(result[0].name, "en_venta")

    def test_create_status(self) -> None:
        """Test creating a new status."""
        status_to_create = StatusDB(
            id=None,
            name="en_alquiler",
            label="En alquiler",
        )

        self.mock_session.exec.return_value = None
        
        def refresh_side_effect(status):
            status.id = 4
        
        self.mock_session.refresh.side_effect = refresh_side_effect

        result = self.repository.create(status_to_create)

        self.mock_session.add.assert_called_once()
        self.mock_session.commit.assert_called_once()


if __name__ == "__main__":
    unittest.main()
