"""Comprehensive test suite for Property API schemas using Pydantic models."""

import unittest
from typing import Dict, Any
from pydantic import ValidationError

from app.infrastructure.api.schemas import (
    PropertyFilterRequest,
    PropertyResponse,
    PropertiesListResponse,
    ErrorResponse,
)


class PropertyFilterRequestTests(unittest.TestCase):
    """Test PropertyFilterRequest schema validation and constraints."""

    def test_valid_filter_with_all_parameters(self) -> None:
        """Test PropertyFilterRequest accepts all optional parameters."""
        filter_data = {
            "year_built": 2020,
            "city": "Bogota",
            "property_condition": "nuevo",
        }
        filter_request = PropertyFilterRequest(**filter_data)

        self.assertEqual(filter_request.year_built, 2020)
        self.assertEqual(filter_request.city, "Bogota")
        self.assertEqual(filter_request.property_condition, "nuevo")

    def test_valid_filter_with_single_parameter(self) -> None:
        """Test PropertyFilterRequest accepts single filter parameter."""
        filter_data = {"city": "Medellin"}
        filter_request = PropertyFilterRequest(**filter_data)

        self.assertEqual(filter_request.city, "Medellin")
        self.assertIsNone(filter_request.year_built)
        self.assertIsNone(filter_request.property_condition)

    def test_filter_with_empty_optional_fields(self) -> None:
        """Test PropertyFilterRequest handles optional fields being None."""
        filter_data = {
            "year_built": None,
            "city": None,
            "property_condition": None,
        }
        filter_request = PropertyFilterRequest(**filter_data)

        self.assertIsNone(filter_request.year_built)
        self.assertIsNone(filter_request.city)
        self.assertIsNone(filter_request.property_condition)

    def test_filter_validation_passes(self) -> None:
        """Test PropertyFilterRequest with no parameters creates valid instance."""
        filter_request = PropertyFilterRequest()

        self.assertIsNone(filter_request.year_built)
        self.assertIsNone(filter_request.city)
        self.assertIsNone(filter_request.property_condition)


class PropertyResponseTests(unittest.TestCase):
    """Test PropertyResponse schema validation and field constraints."""

    def test_valid_property_response_creation(self) -> None:
        """Test PropertyResponse accepts all required fields."""
        property_data = {
            "address": "123 Main St",
            "city": "Bogota",
            "status": "en_venta",
            "price": 250000000,
            "description": "Beautiful apartment in downtown area",
        }
        response = PropertyResponse(**property_data)

        self.assertEqual(response.address, "123 Main St")
        self.assertEqual(response.city, "Bogota")
        self.assertEqual(response.status, "en_venta")
        self.assertEqual(response.price, 250000000)
        self.assertEqual(
            response.description, "Beautiful apartment in downtown area"
        )

    def test_status_validation_accepts_pre_venta(self) -> None:
        """Test PropertyResponse status field accepts 'pre_venta' status."""
        property_data = {
            "address": "456 Oak Ave",
            "city": "Medellin",
            "status": "pre_venta",
            "price": 150000000,
            "description": "Upcoming property",
        }
        response = PropertyResponse(**property_data)

        self.assertEqual(response.status, "pre_venta")

    def test_status_validation_accepts_en_venta(self) -> None:
        """Test PropertyResponse status field accepts 'en_venta' status."""
        property_data = {
            "address": "789 Pine Rd",
            "city": "Cali",
            "status": "en_venta",
            "price": 300000000,
            "description": "Currently for sale",
        }
        response = PropertyResponse(**property_data)

        self.assertEqual(response.status, "en_venta")

    def test_status_validation_accepts_vendido(self) -> None:
        """Test PropertyResponse status field accepts 'vendido' status."""
        property_data = {
            "address": "321 Elm St",
            "city": "Barranquilla",
            "status": "vendido",
            "price": 400000000,
            "description": "Already sold property",
        }
        response = PropertyResponse(**property_data)

        self.assertEqual(response.status, "vendido")

    def test_status_validation_rejects_invalid_status(self) -> None:
        """Test PropertyResponse status validation rejects invalid status values."""
        property_data = {
            "address": "555 Cherry Ln",
            "city": "Armenia",
            "status": "invalid_status",
            "price": 200000000,
            "description": "Property with invalid status",
        }

        with self.assertRaises(ValidationError) as context:
            PropertyResponse(**property_data)

        self.assertIn("Invalid status", str(context.exception))

    def test_all_required_fields_present(self) -> None:
        """Test PropertyResponse requires all fields."""
        incomplete_data = {
            "address": "111 Maple Dr",
            "city": "Cartagena",
            "status": "en_venta",
        }

        with self.assertRaises(ValidationError):
            PropertyResponse(**incomplete_data)


class PropertiesListResponseTests(unittest.TestCase):
    """Test PropertiesListResponse schema for list endpoints."""

    def test_valid_list_response_with_properties(self) -> None:
        """Test PropertiesListResponse contains properties, count, and filters."""
        properties = [
            {
                "address": "123 Main St",
                "city": "Bogota",
                "status": "en_venta",
                "price": 250000000,
                "description": "Downtown apartment",
            },
            {
                "address": "456 Oak Ave",
                "city": "Medellin",
                "status": "pre_venta",
                "price": 150000000,
                "description": "New construction",
            },
        ]
        filters = {"year_built": 2020, "city": "Bogota", "property_condition": None}

        list_data = {
            "properties": properties,
            "total_count": 2,
            "filters_applied": filters,
        }
        response = PropertiesListResponse(**list_data)

        self.assertEqual(len(response.properties), 2)
        self.assertEqual(response.total_count, 2)
        self.assertEqual(response.filters_applied.year_built, 2020)
        self.assertEqual(response.filters_applied.city, "Bogota")

    def test_empty_properties_list(self) -> None:
        """Test PropertiesListResponse handles empty property lists."""
        list_data = {
            "properties": [],
            "total_count": 0,
            "filters_applied": {"city": "NonExistentCity"},
        }
        response = PropertiesListResponse(**list_data)

        self.assertEqual(len(response.properties), 0)
        self.assertEqual(response.total_count, 0)

    def test_filters_applied_preserved(self) -> None:
        """Test PropertiesListResponse preserves filter parameters."""
        properties = [
            {
                "address": "789 Pine Rd",
                "city": "Cali",
                "status": "vendido",
                "price": 400000000,
                "description": "Sold property",
            }
        ]
        filters = {
            "year_built": 2015,
            "city": "Cali",
            "property_condition": "usado",
        }

        list_data = {
            "properties": properties,
            "total_count": 1,
            "filters_applied": filters,
        }
        response = PropertiesListResponse(**list_data)

        self.assertEqual(response.filters_applied.year_built, 2015)
        self.assertEqual(response.filters_applied.city, "Cali")
        self.assertEqual(response.filters_applied.property_condition, "usado")


class ErrorResponseTests(unittest.TestCase):
    """Test ErrorResponse schema for error handling."""

    def test_valid_error_response(self) -> None:
        """Test ErrorResponse creation with error code and message."""
        error_data = {
            "error_code": "PROPERTY_NOT_FOUND",
            "message": "The requested property does not exist",
        }
        response = ErrorResponse(**error_data)

        self.assertEqual(response.error_code, "PROPERTY_NOT_FOUND")
        self.assertEqual(response.message, "The requested property does not exist")
        self.assertIsNone(response.details)

    def test_error_with_optional_details(self) -> None:
        """Test ErrorResponse includes optional details field."""
        error_data = {
            "error_code": "VALIDATION_ERROR",
            "message": "Invalid filter parameters provided",
            "details": {
                "field": "year_built",
                "issue": "must be a positive integer",
                "received": -5,
            },
        }
        response = ErrorResponse(**error_data)

        self.assertEqual(response.error_code, "VALIDATION_ERROR")
        self.assertEqual(response.message, "Invalid filter parameters provided")
        self.assertIsNotNone(response.details)
        self.assertEqual(response.details["field"], "year_built")
        self.assertEqual(response.details["issue"], "must be a positive integer")
        self.assertEqual(response.details["received"], -5)


if __name__ == "__main__":
    unittest.main()
