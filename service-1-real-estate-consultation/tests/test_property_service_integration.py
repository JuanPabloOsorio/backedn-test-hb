"""Integration tests for property service and HTTP server."""

import unittest
import json
from unittest.mock import MagicMock, patch
from http.client import HTTPConnection
from threading import Thread
import time

from app.business.services import PropertyService
from app.infrastructure.api.routes.property import PropertyRequestHandler
from app.infrastructure.api.handlers import PropertyHandler
from app.domain.property import PropertyFilters, Property, PropertyStatus
from app.infrastructure.database.models import PropertyDB
from decimal import Decimal


class PropertyServiceHTTPIntegrationTests(unittest.TestCase):
    """Integration tests for PropertyService with HTTP handler."""

    def setUp(self) -> None:
        """Set up test fixtures."""
        self.mock_repository = MagicMock()

    def test_http_handler_search_without_filters(self) -> None:
        """Test HTTP handler search without filters."""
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

        service = PropertyService(self.mock_repository)
        handler = PropertyHandler(service)

        # Parse empty query string
        filters = handler.parse_query_params("")

        # Get properties
        response = handler.handle_get_properties(filters)

        # Verify response structure
        self.assertIn("properties", response)
        self.assertIn("total_count", response)
        self.assertIn("filters_applied", response)

        # Verify properties count
        self.assertEqual(response["total_count"], 2)
        self.assertEqual(len(response["properties"]), 2)

    def test_http_handler_search_with_city_filter(self) -> None:
        """Test HTTP handler search with city filter."""
        properties_db = [
            PropertyDB(
                id=1, address="123 Main St", city="Bogota", price=250000000,
                description="Cozy apartment", year=2019
            ),
        ]
        self.mock_repository.get_all.return_value = properties_db

        service = PropertyService(self.mock_repository)
        handler = PropertyHandler(service)

        # Parse query with city filter
        filters = handler.parse_query_params("city=Bogota")

        # Get properties
        response = handler.handle_get_properties(filters)

        # Verify response
        self.assertEqual(response["total_count"], 1)
        self.assertEqual(len(response["properties"]), 1)
        self.assertEqual(response["properties"][0]["city"], "Bogota")

    def test_http_handler_search_with_year_filter(self) -> None:
        """Test HTTP handler search with year_built filter."""
        properties_db = [
            PropertyDB(
                id=3, address="789 Elm St", city="Cali", price=150000000,
                description="Spacious house", year=2015
            ),
        ]
        self.mock_repository.get_all.return_value = properties_db

        service = PropertyService(self.mock_repository)
        handler = PropertyHandler(service)

        # Parse query with year filter
        filters = handler.parse_query_params("year_built=2015")

        # Get properties
        response = handler.handle_get_properties(filters)

        # Verify response
        self.assertEqual(response["total_count"], 1)
        self.assertEqual(response["properties"][0]["description"], "Spacious house")

    def test_http_handler_search_with_multiple_filters(self) -> None:
        """Test HTTP handler search with multiple filters."""
        properties_db = [
            PropertyDB(
                id=2, address="456 Oak Ave", city="Medellin", price=350000000,
                description="Modern flat", year=2018
            ),
        ]
        self.mock_repository.get_all.return_value = properties_db

        service = PropertyService(self.mock_repository)
        handler = PropertyHandler(service)

        # Parse query with multiple filters
        filters = handler.parse_query_params("city=Medellin&year_built=2018")

        # Get properties
        response = handler.handle_get_properties(filters)

        # Verify response
        self.assertEqual(response["total_count"], 1)
        prop = response["properties"][0]
        self.assertEqual(prop["city"], "Medellin")

    def test_http_handler_search_no_results(self) -> None:
        """Test HTTP handler search with no matching properties."""
        self.mock_repository.get_all.return_value = []

        service = PropertyService(self.mock_repository)
        handler = PropertyHandler(service)

        # Parse query
        filters = handler.parse_query_params("city=NonexistentCity")

        # Get properties
        response = handler.handle_get_properties(filters)

        # Verify response
        self.assertEqual(response["total_count"], 0)
        self.assertEqual(len(response["properties"]), 0)

    def test_http_handler_response_format(self) -> None:
        """Test HTTP handler response format is correct JSON structure."""
        properties_db = [
            PropertyDB(
                id=1, address="123 Main St", city="Bogota", price=250000000,
                description="Cozy apartment", year=2019
            ),
        ]
        self.mock_repository.get_all.return_value = properties_db

        service = PropertyService(self.mock_repository)
        handler = PropertyHandler(service)

        filters = handler.parse_query_params("city=Bogota")
        response = handler.handle_get_properties(filters)

        # Verify response structure
        self.assertIsInstance(response, dict)
        self.assertIn("properties", response)
        self.assertIn("total_count", response)
        self.assertIn("filters_applied", response)

        # Verify property structure
        prop = response["properties"][0]
        self.assertIn("address", prop)
        self.assertIn("city", prop)
        self.assertIn("status", prop)
        self.assertIn("price", prop)
        self.assertIn("description", prop)

    def test_http_handler_property_serialization(self) -> None:
        """Test that properties are correctly serialized for JSON response."""
        properties_db = [
            PropertyDB(
                id=1, address="123 Main St", city="Bogota", price=250000000,
                description="Cozy apartment", year=2019
            ),
        ]
        self.mock_repository.get_all.return_value = properties_db

        service = PropertyService(self.mock_repository)
        handler = PropertyHandler(service)

        filters = handler.parse_query_params("")
        response = handler.handle_get_properties(filters)

        # Verify serialization
        prop = response["properties"][0]
        self.assertEqual(prop["address"], "123 Main St")
        self.assertEqual(prop["city"], "Bogota")
        self.assertEqual(prop["status"], "en_venta")
        self.assertEqual(prop["price"], 250000000)
        self.assertEqual(prop["description"], "Cozy apartment")

    def test_http_handler_filters_applied_in_response(self) -> None:
        """Test that filters_applied field contains the filters used."""
        self.mock_repository.get_all.return_value = []

        service = PropertyService(self.mock_repository)
        handler = PropertyHandler(service)

        filters = handler.parse_query_params("city=Bogota&year_built=2020")
        response = handler.handle_get_properties(filters)

        # Verify filters_applied field
        self.assertIn("filters_applied", response)
        filters_applied = response["filters_applied"]
        self.assertEqual(filters_applied["city"], "Bogota")
        self.assertEqual(filters_applied["year_built"], 2020)

    def test_service_to_domain_mapping_in_response(self) -> None:
        """Test that domain model mapping is reflected in the response."""
        properties_db = [
            PropertyDB(
                id=1, address="123 Main St", city="Bogota", price=250000000,
                description="Cozy apartment", year=2019
            ),
        ]
        self.mock_repository.get_all.return_value = properties_db

        service = PropertyService(self.mock_repository)
        handler = PropertyHandler(service)

        filters = handler.parse_query_params("")
        response = handler.handle_get_properties(filters)

        # Verify domain model mapping is in response
        prop = response["properties"][0]
        self.assertEqual(prop["address"], "123 Main St")
        self.assertEqual(prop["city"], "Bogota")
        # status should be mapped from PropertyStatus enum
        self.assertEqual(prop["status"], "en_venta")

    def test_http_handler_with_filters_json_test_cases(self) -> None:
        """Test HTTP handler with test cases from filters.json."""
        # Test case: Filter by city only
        properties_db = [
            PropertyDB(
                id=1, address="123 Main St", city="Bogota", price=250000000,
                description="Cozy apartment", year=2019
            ),
        ]
        self.mock_repository.get_all.return_value = properties_db

        service = PropertyService(self.mock_repository)
        handler = PropertyHandler(service)

        filters = handler.parse_query_params("city=Bogota")
        response = handler.handle_get_properties(filters)

        self.assertEqual(response["total_count"], 1)
        self.assertEqual(response["properties"][0]["city"], "Bogota")

        # Test case: Filter by year built only
        self.mock_repository.get_all.reset_mock()
        properties_db = [
            PropertyDB(
                id=3, address="789 Elm St", city="Cali", price=150000000,
                description="Spacious house", year=2015
            ),
        ]
        self.mock_repository.get_all.return_value = properties_db

        filters = handler.parse_query_params("year_built=2015")
        response = handler.handle_get_properties(filters)

        self.assertEqual(response["total_count"], 1)

    def test_http_handler_empty_query_string(self) -> None:
        """Test HTTP handler with empty query string returns all properties."""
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

        service = PropertyService(self.mock_repository)
        handler = PropertyHandler(service)

        filters = handler.parse_query_params("")
        response = handler.handle_get_properties(filters)

        self.assertEqual(response["total_count"], 2)
        self.assertEqual(len(response["properties"]), 2)

    def test_property_request_handler_initialization(self) -> None:
        """Test that PropertyRequestHandler can be initialized with service."""
        mock_repository = MagicMock()
        service = PropertyService(mock_repository)

        # Set the class variable
        PropertyRequestHandler.property_service = service

        # Verify it was set
        self.assertIsNotNone(PropertyRequestHandler.property_service)
        self.assertEqual(PropertyRequestHandler.property_service, service)


if __name__ == "__main__":
    unittest.main()
