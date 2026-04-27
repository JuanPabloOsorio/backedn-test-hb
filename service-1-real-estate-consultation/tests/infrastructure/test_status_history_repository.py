"""Tests for status history repository."""

import unittest
from datetime import datetime
from unittest.mock import MagicMock

from app.infrastructure.database.models import StatusHistoryDB
from app.infrastructure.database.repositories import StatusHistoryRepository


class StatusHistoryRepositoryTests(unittest.TestCase):
    """Test suite for StatusHistoryRepository."""

    def setUp(self) -> None:
        """Set up test fixtures."""
        self.mock_session = MagicMock()
        self.repository = StatusHistoryRepository(self.mock_session)

    def test_get_by_id_returns_history(self) -> None:
        """Test getting a status history entry by ID."""
        history_db = StatusHistoryDB(
            id=1, property_id=10, status_id=2,
            update_date=datetime(2026, 1, 1, 15, 30, 0)
        )
        
        mock_exec = MagicMock()
        mock_exec.first.return_value = history_db
        self.mock_session.exec.return_value = mock_exec

        result = self.repository.get_by_id(1)

        self.assertIsInstance(result, StatusHistoryDB)
        self.assertEqual(result.id, 1)
        self.assertEqual(result.property_id, 10)

    def test_get_by_id_returns_none_when_not_found(self) -> None:
        """Test getting a status history entry by ID when not found."""
        mock_exec = MagicMock()
        mock_exec.first.return_value = None
        self.mock_session.exec.return_value = mock_exec

        result = self.repository.get_by_id(999)

        self.assertIsNone(result)

    def test_get_by_property_id_returns_history_entries(self) -> None:
        """Test getting all status history entries for a property."""
        histories = [
            StatusHistoryDB(
                id=1, property_id=10, status_id=1,
                update_date=datetime(2025, 12, 1, 10, 0, 0)
            ),
            StatusHistoryDB(
                id=2, property_id=10, status_id=2,
                update_date=datetime(2026, 1, 1, 15, 30, 0)
            ),
        ]
        
        mock_exec = MagicMock()
        mock_exec.all.return_value = histories
        self.mock_session.exec.return_value = mock_exec

        result = self.repository.get_by_property_id(10)

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0].property_id, 10)
        self.assertEqual(result[1].property_id, 10)

    def test_create_status_history(self) -> None:
        """Test creating a new status history entry."""
        history_to_create = StatusHistoryDB(
            id=None,
            property_id=10,
            status_id=2,
            update_date=datetime(2026, 1, 1, 15, 30, 0),
        )

        self.mock_session.exec.return_value = None
        
        def refresh_side_effect(history):
            history.id = 3
        
        self.mock_session.refresh.side_effect = refresh_side_effect

        result = self.repository.create(history_to_create)

        self.mock_session.add.assert_called_once()
        self.mock_session.commit.assert_called_once()


if __name__ == "__main__":
    unittest.main()
