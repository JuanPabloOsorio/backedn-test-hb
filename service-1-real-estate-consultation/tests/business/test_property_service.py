"""Unit tests for property service."""

import unittest
import json
from unittest.mock import MagicMock
from decimal import Decimal

from app.business.services import PropertyService
from app.domain.property import PropertyFilters, PropertyStatus
from app.infrastructure.database.models import PropertyDB


class PropertyServiceTests(unittest.TestCase):
    """Test suite for PropertyService."""

    def setUp(self) -> None:
        """Set up test fixtures."""
        self.mock_repository = MagicMock()
        self.service = PropertyService(self.mock_repository)

    def test_search_without_filters_returns_all_properties(self) -> None:
        """Test searching without filters returns all properties."""
        properties_db = [
            PropertyDB(
                id=1, address="123 Main St", city="Bogota", price=250000000,
                description="Cozy apartment", year=2019
            ),
            PropertyDB(
                id=2, address="456 Oak Ave", city="Medellin", price=350000000,
                description="Modern flat", year=2020
            ),
        ]
        self.mock_repository.get_all.return_value = properties_db

        result = self.service.search()

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0].id, 1)
        self.assertEqual(result[1].id, 2)
        self.mock_repository.get_all.assert_called_once_with(None)

    def test_search_with_city_filter(self) -> None:
        """Test searching with city filter."""
        filters = PropertyFilters(city="Bogota", year_built=None, condition=None)
        properties_db = [
            PropertyDB(
                id=1, address="123 Main St", city="Bogota", price=250000000,
                description="Cozy apartment", year=2019
            ),
        ]
        self.mock_repository.get_all.return_value = properties_db

        result = self.service.search(filters)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].city, "Bogota")
        self.mock_repository.get_all.assert_called_once_with(filters)

    def test_search_with_year_built_filter(self) -> None:
        """Test searching with year_built filter."""
        filters = PropertyFilters(year_built=2015, city=None, condition=None)
        properties_db = [
            PropertyDB(
                id=3, address="789 Elm St", city="Cali", price=150000000,
                description="Spacious house", year=2015
            ),
        ]
        self.mock_repository.get_all.return_value = properties_db

        result = self.service.search(filters)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].year_built, 2015)

    def test_search_with_multiple_filters(self) -> None:
        """Test searching with multiple filters."""
        filters = PropertyFilters(city="Medellin", year_built=2018, condition=None)
        properties_db = [
            PropertyDB(
                id=2, address="456 Oak Ave", city="Medellin", price=350000000,
                description="Modern flat", year=2018
            ),
        ]
        self.mock_repository.get_all.return_value = properties_db

        result = self.service.search(filters)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].city, "Medellin")
        self.assertEqual(result[0].year_built, 2018)

    def test_search_returns_empty_when_no_matches(self) -> None:
        """Test searching raises NoResultsError when no properties match."""
        from app.business.exceptions import NoResultsError
        
        filters = PropertyFilters(city="NonexistentCity", year_built=None, condition=None)
        self.mock_repository.get_all.return_value = []

        with self.assertRaises(NoResultsError):
            self.service.search(filters)

    def test_search_handles_repository_exceptions(self) -> None:
        """Test search raises ApplicationError on repository exceptions."""
        from app.business.exceptions import InternalServerError
        
        self.mock_repository.get_all.side_effect = Exception("Database error")

        with self.assertRaises(InternalServerError):
            self.service.search()

    def test_search_maps_database_to_domain_correctly(self) -> None:
        """Test that database models are correctly mapped to domain models."""
        properties_db = [
            PropertyDB(
                id=1, address="123 Main St", city="Bogota", price=250000000,
                description="Cozy apartment", year=2019
            ),
        ]
        self.mock_repository.get_all.return_value = properties_db

        result = self.service.search()

        self.assertEqual(len(result), 1)
        prop = result[0]
        self.assertEqual(prop.id, 1)
        self.assertEqual(prop.address, "123 Main St")
        self.assertEqual(prop.city, "Bogota")
        self.assertEqual(prop.sale_price, Decimal("250000000"))
        self.assertEqual(prop.description, "Cozy apartment")
        self.assertEqual(prop.year_built, 2019)
        self.assertEqual(prop.status, PropertyStatus.EN_VENTA)

    def test_search_converts_price_to_decimal(self) -> None:
        """Test that price is correctly converted to Decimal."""
        properties_db = [
            PropertyDB(
                id=1, address="123 Main St", city="Bogota", price=250000000,
                description="Cozy apartment", year=2019
            ),
        ]
        self.mock_repository.get_all.return_value = properties_db

        result = self.service.search()

        self.assertIsInstance(result[0].sale_price, Decimal)
        self.assertEqual(result[0].sale_price, Decimal("250000000"))

    def test_search_with_bogota_year_2020(self) -> None:
        """Test search with Bogota city and 2020 year from filters.json."""
        filters = PropertyFilters(city="Bogota", year_built=2020, condition=None)
        properties_db = [
            PropertyDB(
                id=5, address="999 Presidential Ave", city="Bogota", price=500000000,
                description="Luxury penthouse", year=2020
            ),
        ]
        self.mock_repository.get_all.return_value = properties_db

        result = self.service.search(filters)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].city, "Bogota")
        self.assertEqual(result[0].year_built, 2020)

    def test_search_with_all_three_filters(self) -> None:
        """Test search with city, year, and condition filters."""
        filters = PropertyFilters(city="Cartagena", year_built=2012, condition="good")
        properties_db = [
            PropertyDB(
                id=4, address="100 Colonial St", city="Cartagena", price=300000000,
                description="good colonial house", year=2012
            ),
        ]
        self.mock_repository.get_all.return_value = properties_db

        result = self.service.search(filters)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].city, "Cartagena")
        self.assertEqual(result[0].year_built, 2012)

    def test_search_multiple_properties_with_filters(self) -> None:
        """Test searching returns multiple properties when they match filters."""
        filters = PropertyFilters(city="Medellin", year_built=None, condition=None)
        properties_db = [
            PropertyDB(
                id=2, address="456 Oak Ave", city="Medellin", price=350000000,
                description="Modern flat", year=2020
            ),
            PropertyDB(
                id=6, address="333 Valley St", city="Medellin", price=280000000,
                description="Contemporary house", year=2018
            ),
        ]
        self.mock_repository.get_all.return_value = properties_db

        result = self.service.search(filters)

        self.assertEqual(len(result), 2)
        self.assertTrue(all(prop.city == "Medellin" for prop in result))

    def test_search_with_empty_filters(self) -> None:
        """Test searching with empty filter object."""
        filters = PropertyFilters()
        properties_db = [
            PropertyDB(
                id=1, address="123 Main St", city="Bogota", price=250000000,
                description="Cozy apartment", year=2019
            ),
        ]
        self.mock_repository.get_all.return_value = properties_db

        result = self.service.search(filters)

        self.assertEqual(len(result), 1)
        self.mock_repository.get_all.assert_called_once_with(filters)


if __name__ == "__main__":
    unittest.main()
