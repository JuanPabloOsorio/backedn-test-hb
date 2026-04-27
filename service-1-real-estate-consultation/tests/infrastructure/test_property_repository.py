"""Tests for property repository."""

import unittest
from unittest.mock import MagicMock

from app.infrastructure.database.models import PropertyDB
from app.infrastructure.database.repositories import PropertyRepository
from app.domain.property import PropertyFilters


class PropertyRepositoryTests(unittest.TestCase):
    """Test suite for PropertyRepository."""

    def setUp(self) -> None:
        """Set up test fixtures."""
        self.mock_session = MagicMock()
        self.repository = PropertyRepository(self.mock_session)

    def test_get_by_id_returns_property(self) -> None:
        """Test getting a property by ID."""
        property_db = PropertyDB(
            id=1, address="123 Main St", city="Bogota", price=250000000,
            description="Cozy apartment", year=2019
        )
        
        mock_exec = MagicMock()
        mock_exec.first.return_value = property_db
        self.mock_session.exec.return_value = mock_exec

        result = self.repository.get_by_id(1)

        self.assertIsInstance(result, PropertyDB)
        self.assertEqual(result.id, 1)
        self.assertEqual(result.address, "123 Main St")

    def test_get_by_id_returns_none_when_not_found(self) -> None:
        """Test getting a property by ID when not found."""
        mock_exec = MagicMock()
        mock_exec.first.return_value = None
        self.mock_session.exec.return_value = mock_exec

        result = self.repository.get_by_id(999)

        self.assertIsNone(result)

    def test_get_all_returns_properties(self) -> None:
        """Test getting all properties."""
        properties = [
            PropertyDB(
                id=1, address="123 Main St", city="Bogota", price=250000000,
                description="Cozy apartment", year=2019
            ),
            PropertyDB(
                id=2, address="456 Oak Ave", city="Medellin", price=350000000,
                description="Modern flat", year=2020
            ),
        ]
        
        mock_exec = MagicMock()
        mock_exec.all.return_value = properties
        self.mock_session.exec.return_value = mock_exec

        result = self.repository.get_all()

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0].id, 1)
        self.assertEqual(result[1].id, 2)

    def test_get_all_with_city_filter(self) -> None:
        """Test getting properties with city filter."""
        properties = [
            PropertyDB(
                id=1, address="123 Main St", city="Bogota", price=250000000,
                description="Cozy apartment", year=2019
            ),
        ]
        
        mock_exec = MagicMock()
        mock_exec.all.return_value = properties
        self.mock_session.exec.return_value = mock_exec

        filters = PropertyFilters(city="Bogota", year_built=None, condition=None)
        result = self.repository.get_all(filters)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].city, "Bogota")

    def test_create_property(self) -> None:
        """Test creating a new property."""
        property_to_create = PropertyDB(
            id=None,
            address="789 Elm St",
            city="Cali",
            price=150000000,
            description="Spacious house",
            year=2015,
        )
        
        created_property = PropertyDB(
            id=3,
            address="789 Elm St",
            city="Cali",
            price=150000000,
            description="Spacious house",
            year=2015,
        )

        self.mock_session.exec.return_value = None
        
        def refresh_side_effect(prop):
            prop.id = 3
        
        self.mock_session.refresh.side_effect = refresh_side_effect

        result = self.repository.create(property_to_create)

        self.mock_session.add.assert_called_once()
        self.mock_session.commit.assert_called_once()

    def test_delete_property(self) -> None:
        """Test deleting a property."""
        property_db = PropertyDB(
            id=1, address="123 Main St", city="Bogota", price=250000000,
            description="Cozy apartment", year=2019
        )
        
        mock_exec = MagicMock()
        mock_exec.first.return_value = property_db
        self.mock_session.exec.return_value = mock_exec

        result = self.repository.delete(1)

        self.assertTrue(result)
        self.mock_session.delete.assert_called_once()
        self.mock_session.commit.assert_called()

    def test_delete_property_not_found(self) -> None:
        """Test deleting a non-existent property."""
        mock_exec = MagicMock()
        mock_exec.first.return_value = None
        self.mock_session.exec.return_value = mock_exec

        result = self.repository.delete(999)

        self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()

