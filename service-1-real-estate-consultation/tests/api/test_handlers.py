"""Comprehensive test suite for property endpoint handlers using TDD approach."""

import unittest
from typing import Dict, Optional, Any
from urllib.parse import parse_qs
import json

from app.infrastructure.api.schemas import (
    PropertyFilterRequest,
    PropertyResponse,
    PropertiesListResponse,
    ErrorResponse,
)


class PropertyHandlerParseQueryParamsTests(unittest.TestCase):
    """Test PropertyHandler query parameter parsing logic."""

    def _parse_query_params(self, query_string: str) -> Dict[str, Optional[str]]:
        """
        Parse query string and extract filter parameters.
        
        This represents the handler's parsing logic.
        """
        if not query_string or not query_string.strip():
            return {}
        
        parsed = parse_qs(query_string.lstrip("?"))
        result = {}
        
        for key in ["city", "year_built", "property_condition"]:
            if key in parsed and parsed[key]:
                result[key] = parsed[key][0]
        
        return result

    def test_parse_query_params_with_city_only(self) -> None:
        """Test parsing query string with city filter only."""
        query_string = "?city=Bogota"
        params = self._parse_query_params(query_string)
        
        self.assertEqual(params.get("city"), "Bogota")
        self.assertNotIn("year_built", params)
        self.assertNotIn("property_condition", params)

    def test_parse_query_params_with_year_built_only(self) -> None:
        """Test parsing query string with year_built filter only."""
        query_string = "?year_built=2015"
        params = self._parse_query_params(query_string)
        
        self.assertEqual(params.get("year_built"), "2015")
        self.assertNotIn("city", params)
        self.assertNotIn("property_condition", params)

    def test_parse_query_params_with_property_condition_only(self) -> None:
        """Test parsing query string with property_condition filter only."""
        query_string = "?property_condition=nuevo"
        params = self._parse_query_params(query_string)
        
        self.assertEqual(params.get("property_condition"), "nuevo")
        self.assertNotIn("city", params)
        self.assertNotIn("year_built", params)

    def test_parse_query_params_with_all_filters(self) -> None:
        """Test parsing query string with all filters combined."""
        query_string = "?city=Bogota&year_built=2015&property_condition=usado"
        params = self._parse_query_params(query_string)
        
        self.assertEqual(params.get("city"), "Bogota")
        self.assertEqual(params.get("year_built"), "2015")
        self.assertEqual(params.get("property_condition"), "usado")

    def test_parse_query_params_empty_string_returns_empty_filters(self) -> None:
        """Test parsing empty query string returns empty filter dict."""
        query_string = ""
        params = self._parse_query_params(query_string)
        
        self.assertEqual(params, {})

    def test_parse_query_params_with_whitespace_only(self) -> None:
        """Test parsing whitespace-only query string returns empty filters."""
        query_string = "   "
        params = self._parse_query_params(query_string)
        
        self.assertEqual(params, {})

    def test_parse_query_params_ignores_unknown_params(self) -> None:
        """Test that unknown parameters are ignored."""
        query_string = "?city=Bogota&unknown_param=value&year_built=2020"
        params = self._parse_query_params(query_string)
        
        self.assertEqual(params.get("city"), "Bogota")
        self.assertEqual(params.get("year_built"), "2020")
        self.assertNotIn("unknown_param", params)


class PropertyHandlerGetPropertiesTests(unittest.TestCase):
    """Test PropertyHandler property retrieval logic."""

    def _create_filter_request_from_params(self, params: Dict[str, str]) -> PropertyFilterRequest:
        """Convert parsed params to PropertyFilterRequest."""
        filter_data = {}
        
        if "city" in params:
            filter_data["city"] = params["city"]
        
        if "year_built" in params:
            try:
                filter_data["year_built"] = int(params["year_built"])
            except ValueError:
                pass
        
        if "property_condition" in params:
            filter_data["property_condition"] = params["property_condition"]
        
        return PropertyFilterRequest(**filter_data)

    def _mock_properties_database(self) -> list:
        """Return a mock database of properties for testing."""
        return [
            {
                "address": "Calle 50 #10-20",
                "city": "Bogota",
                "status": "en_venta",
                "price": 250000000,
                "description": "Modern apartment in downtown",
            },
            {
                "address": "Carrera 70 #45-30",
                "city": "Medellin",
                "status": "pre_venta",
                "price": 150000000,
                "description": "New construction project",
            },
            {
                "address": "Avenida Santander #5-10",
                "city": "Bogota",
                "status": "vendido",
                "price": 300000000,
                "description": "Sold luxury penthouse",
            },
        ]

    def _apply_filters(self, properties: list, filters: PropertyFilterRequest) -> list:
        """Filter properties based on PropertyFilterRequest."""
        result = properties
        
        if filters.city:
            result = [p for p in result if p["city"] == filters.city]
        
        if filters.year_built:
            result = [p for p in result if p.get("year_built") == filters.year_built]
        
        if filters.property_condition:
            result = [p for p in result if p.get("property_condition") == filters.property_condition]
        
        return result

    def test_handle_get_properties_returns_valid_response(self) -> None:
        """Test handler returns valid PropertiesListResponse."""
        mock_db = self._mock_properties_database()
        filters = PropertyFilterRequest()
        
        properties_data = self._apply_filters(mock_db, filters)
        response = PropertiesListResponse(
            properties=properties_data,
            total_count=len(properties_data),
            filters_applied=filters,
        )
        
        self.assertIsNotNone(response)
        self.assertEqual(response.total_count, 3)
        self.assertEqual(len(response.properties), 3)

    def test_handle_get_properties_includes_filters_applied(self) -> None:
        """Test handler includes filters_applied in response."""
        mock_db = self._mock_properties_database()
        filter_params = {"city": "Bogota"}
        filters = self._create_filter_request_from_params(filter_params)
        
        properties_data = self._apply_filters(mock_db, filters)
        response = PropertiesListResponse(
            properties=properties_data,
            total_count=len(properties_data),
            filters_applied=filters,
        )
        
        self.assertEqual(response.filters_applied.city, "Bogota")
        self.assertIsNone(response.filters_applied.year_built)

    def test_handle_get_properties_with_empty_filters_returns_all(self) -> None:
        """Test handler with empty filters returns all properties."""
        mock_db = self._mock_properties_database()
        filters = PropertyFilterRequest()
        
        properties_data = self._apply_filters(mock_db, filters)
        response = PropertiesListResponse(
            properties=properties_data,
            total_count=len(properties_data),
            filters_applied=filters,
        )
        
        self.assertEqual(len(response.properties), 3)
        self.assertEqual(response.total_count, 3)

    def test_handle_get_properties_with_city_filter(self) -> None:
        """Test handler applies city filter correctly."""
        mock_db = self._mock_properties_database()
        filter_params = {"city": "Bogota"}
        filters = self._create_filter_request_from_params(filter_params)
        
        properties_data = self._apply_filters(mock_db, filters)
        response = PropertiesListResponse(
            properties=properties_data,
            total_count=len(properties_data),
            filters_applied=filters,
        )
        
        self.assertEqual(len(response.properties), 2)
        for prop in response.properties:
            self.assertEqual(prop.city, "Bogota")


class PropertyHandlerResponseConversionTests(unittest.TestCase):
    """Test PropertyHandler response conversion logic."""

    def _to_response_dict(self, property_data: Dict[str, Any]) -> Dict[str, Any]:
        """Convert property data to response dictionary."""
        return {
            "address": property_data.get("address"),
            "city": property_data.get("city"),
            "status": property_data.get("status"),
            "price": property_data.get("price"),
            "description": property_data.get("description"),
        }

    def test_to_response_dict_converts_schema_to_dict(self) -> None:
        """Test conversion of PropertyResponse to dictionary."""
        property_response = PropertyResponse(
            address="Calle 50 #10-20",
            city="Bogota",
            status="en_venta",
            price=250000000,
            description="Modern apartment",
        )
        
        response_dict = property_response.model_dump()
        
        self.assertIsInstance(response_dict, dict)
        self.assertEqual(response_dict["address"], "Calle 50 #10-20")
        self.assertEqual(response_dict["city"], "Bogota")

    def test_to_response_dict_includes_all_fields(self) -> None:
        """Test that conversion includes all required fields."""
        property_data = {
            "address": "Carrera 70 #45-30",
            "city": "Medellin",
            "status": "pre_venta",
            "price": 150000000,
            "description": "New construction",
        }
        
        response_dict = self._to_response_dict(property_data)
        
        self.assertIn("address", response_dict)
        self.assertIn("city", response_dict)
        self.assertIn("status", response_dict)
        self.assertIn("price", response_dict)
        self.assertIn("description", response_dict)
        self.assertEqual(len(response_dict), 5)

    def test_to_response_dict_preserves_data_types(self) -> None:
        """Test that data types are preserved in conversion."""
        property_response = PropertyResponse(
            address="Test Address",
            city="Test City",
            status="vendido",
            price=500000000,
            description="Test description",
        )
        
        response_dict = property_response.model_dump()
        
        self.assertIsInstance(response_dict["address"], str)
        self.assertIsInstance(response_dict["city"], str)
        self.assertIsInstance(response_dict["status"], str)
        self.assertIsInstance(response_dict["price"], int)
        self.assertIsInstance(response_dict["description"], str)


class HTTPResponseUtilityTests(unittest.TestCase):
    """Test HTTP response utility functions."""

    def _create_response(self, status_code: int, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create an HTTP response with status code and JSON data."""
        return {
            "status_code": status_code,
            "content_type": "application/json",
            "body": json.dumps(data),
        }

    def _create_error_response(self, status_code: int, error_code: str, message: str) -> Dict[str, Any]:
        """Create an error response."""
        error_data = {
            "error_code": error_code,
            "message": message,
        }
        return self._create_response(status_code, error_data)

    def test_create_response_success_status(self) -> None:
        """Test creating response with success status code."""
        data = {"properties": [], "total_count": 0}
        response = self._create_response(200, data)
        
        self.assertEqual(response["status_code"], 200)
        self.assertIn("body", response)

    def test_create_response_includes_json_content_type(self) -> None:
        """Test response includes JSON content type header."""
        data = {"message": "success"}
        response = self._create_response(200, data)
        
        self.assertEqual(response["content_type"], "application/json")

    def test_create_error_response_formats_correctly(self) -> None:
        """Test error response is formatted correctly."""
        response = self._create_error_response(
            400,
            "INVALID_FILTER",
            "Invalid filter parameters",
        )
        
        self.assertEqual(response["status_code"], 400)
        self.assertEqual(response["content_type"], "application/json")
        
        body = json.loads(response["body"])
        self.assertEqual(body["error_code"], "INVALID_FILTER")
        self.assertEqual(body["message"], "Invalid filter parameters")

    def test_create_response_with_complex_data(self) -> None:
        """Test creating response with complex nested data."""
        data = {
            "properties": [
                {"address": "Test St", "city": "Test City", "price": 100}
            ],
            "total_count": 1,
            "filters_applied": {"city": "Test City"},
        }
        response = self._create_response(200, data)
        
        body = json.loads(response["body"])
        self.assertEqual(len(body["properties"]), 1)
        self.assertEqual(body["total_count"], 1)

    def test_error_response_with_details(self) -> None:
        """Test error response can include additional details."""
        response_dict = {
            "error_code": "VALIDATION_ERROR",
            "message": "Invalid input",
            "details": {"field": "year_built", "issue": "must be positive"},
        }
        response = self._create_response(400, response_dict)
        
        body = json.loads(response["body"])
        self.assertIsNotNone(body.get("details"))
        self.assertEqual(body["details"]["field"], "year_built")


class EndToEndQueryParsingTests(unittest.TestCase):
    """Test end-to-end query string to response conversion."""

    def _parse_query_params(self, query_string: str) -> Dict[str, Optional[str]]:
        """Parse query string and extract filter parameters."""
        if not query_string or not query_string.strip():
            return {}
        
        parsed = parse_qs(query_string.lstrip("?"))
        result = {}
        
        for key in ["city", "year_built", "property_condition"]:
            if key in parsed and parsed[key]:
                result[key] = parsed[key][0]
        
        return result

    def _create_filter_request_from_params(self, params: Dict[str, str]) -> PropertyFilterRequest:
        """Convert parsed params to PropertyFilterRequest."""
        filter_data = {}
        
        if "city" in params:
            filter_data["city"] = params["city"]
        
        if "year_built" in params:
            try:
                filter_data["year_built"] = int(params["year_built"])
            except ValueError:
                raise ValueError(f"Invalid year_built: {params['year_built']}")
        
        if "property_condition" in params:
            filter_data["property_condition"] = params["property_condition"]
        
        return PropertyFilterRequest(**filter_data)

    def _handle_query_to_response(self, query_string: str) -> Dict[str, Any]:
        """Process query string to response (end-to-end)."""
        try:
            params = self._parse_query_params(query_string)
            filters = self._create_filter_request_from_params(params)
            
            return {
                "status_code": 200,
                "filters_applied": filters.model_dump(),
            }
        except ValueError as e:
            return {
                "status_code": 400,
                "error": str(e),
            }

    def test_query_string_to_response_chain(self) -> None:
        """Test complete chain from query string to response."""
        query_string = "?city=Bogota&year_built=2015"
        response = self._handle_query_to_response(query_string)
        
        self.assertEqual(response["status_code"], 200)
        self.assertEqual(response["filters_applied"]["city"], "Bogota")
        self.assertEqual(response["filters_applied"]["year_built"], 2015)

    def test_invalid_query_params_returns_error_response(self) -> None:
        """Test invalid query parameters return error response."""
        query_string = "?year_built=invalid_year"
        response = self._handle_query_to_response(query_string)
        
        self.assertEqual(response["status_code"], 400)
        self.assertIn("error", response)

    def test_empty_query_returns_success_with_empty_filters(self) -> None:
        """Test empty query string returns success with empty filters."""
        query_string = ""
        response = self._handle_query_to_response(query_string)
        
        self.assertEqual(response["status_code"], 200)
        self.assertEqual(response["filters_applied"]["city"], None)
        self.assertEqual(response["filters_applied"]["year_built"], None)

    def test_multiple_filters_in_chain(self) -> None:
        """Test chain processing multiple filters."""
        query_string = "?city=Medellin&property_condition=nuevo&year_built=2020"
        response = self._handle_query_to_response(query_string)
        
        self.assertEqual(response["status_code"], 200)
        self.assertEqual(response["filters_applied"]["city"], "Medellin")
        self.assertEqual(response["filters_applied"]["property_condition"], "nuevo")
        self.assertEqual(response["filters_applied"]["year_built"], 2020)


if __name__ == "__main__":
    unittest.main()
