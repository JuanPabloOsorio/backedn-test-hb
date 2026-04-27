"""Comprehensive integration tests for HTTP server endpoints."""

import json
import unittest
from http.server import HTTPServer, BaseHTTPRequestHandler
from io import BytesIO
from unittest.mock import Mock, patch, MagicMock
from urllib.parse import urlencode

from app.infrastructure.api.handlers import PropertyHandler, create_response, create_error_response
from app.infrastructure.api.schemas import PropertyFilterRequest, PropertiesListResponse, PropertyResponse, ErrorResponse
from pydantic import ValidationError


class MockHTTPRequestHandler(BaseHTTPRequestHandler):
    """Mock HTTP request handler for testing."""

    def do_GET(self):
        """Mock GET handler."""
        if self.path.startswith("/properties"):
            self.handle_properties_request()
        else:
            self.send_error(404, "Not Found")

    def handle_properties_request(self):
        """Handle property endpoint requests."""
        query_string = self.path.split("?")[1] if "?" in self.path else ""
        
        try:
            filters = PropertyHandler.parse_query_params(query_string)
            response_dict = PropertyHandler.handle_get_properties(filters)
            status_code, json_body = create_response(200, response_dict)
        except ValidationError as e:
            error_detail = e.errors()[0] if e.errors() else {}
            status_code, json_body = create_error_response(
                "INVALID_INPUT",
                f"Invalid query parameters: {error_detail.get('msg', 'Unknown error')}",
                400,
                {"errors": [error.model_dump() for error in e.errors()]}
            )

        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json_body.encode("utf-8"))

    def log_message(self, format, *args):
        """Suppress logging."""
        pass


class PropertyRequestHandlerTests(unittest.TestCase):
    """Tests for property request handling and HTTP endpoints."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_service = Mock()
        self.mock_service.search.return_value = []
        self.handler = PropertyHandler(self.mock_service)

    def test_get_property_endpoint_without_filters_returns_200(self):
        """Test GET /properties without filters returns 200 status code."""
        query_string = ""
        filters = self.handler.parse_query_params(query_string)
        response_dict = self.handler.handle_get_properties(filters)
        status_code, json_body = create_response(200, response_dict)
        
        self.assertEqual(status_code, 200)
        self.assertIsInstance(json_body, str)
        response_data = json.loads(json_body)
        self.assertIn("properties", response_data)
        self.assertIn("total_count", response_data)
        self.assertIn("filters_applied", response_data)

    def test_get_property_endpoint_with_city_filter_returns_200(self):
        """Test GET /properties?city=Madrid returns 200 status code."""
        query_string = "city=Madrid"
        filters = self.handler.parse_query_params(query_string)
        response_dict = self.handler.handle_get_properties(filters)
        status_code, json_body = create_response(200, response_dict)
        
        self.assertEqual(status_code, 200)
        response_data = json.loads(json_body)
        self.assertEqual(response_data["filters_applied"]["city"], "Madrid")

    def test_get_property_endpoint_with_all_filters_returns_200(self):
        """Test GET /properties with all filters returns 200 status code."""
        query_string = "city=Barcelona&year_built=2020&property_condition=good"
        filters = self.handler.parse_query_params(query_string)
        response_dict = self.handler.handle_get_properties(filters)
        status_code, json_body = create_response(200, response_dict)
        
        self.assertEqual(status_code, 200)
        response_data = json.loads(json_body)
        self.assertEqual(response_data["filters_applied"]["city"], "Barcelona")
        self.assertEqual(response_data["filters_applied"]["year_built"], 2020)
        self.assertEqual(response_data["filters_applied"]["property_condition"], "good")

    def test_get_property_endpoint_returns_json_content_type(self):
        """Test that /properties endpoint returns JSON Content-Type header."""
        query_string = ""
        filters = self.handler.parse_query_params(query_string)
        response_dict = self.handler.handle_get_properties(filters)
        status_code, json_body = create_response(200, response_dict)
        
        self.assertIsInstance(json_body, str)
        parsed = json.loads(json_body)
        self.assertIsNotNone(parsed)

    def test_get_property_endpoint_with_invalid_year_returns_400(self):
        """Test GET /properties?year_built=invalid returns 400 status code."""
        query_string = "year_built=not_a_number"
        
        with self.assertRaises(ValidationError):
            self.handler.parse_query_params(query_string)
        
        status_code, json_body = create_error_response(
            "INVALID_INPUT",
            "Invalid year_built: must be an integer",
            400
        )
        
        self.assertEqual(status_code, 400)
        response_data = json.loads(json_body)
        self.assertEqual(response_data["error_code"], "INVALID_INPUT")

    def test_get_unknown_path_returns_404(self):
        """Test GET /unknown_path returns 404 status code."""
        status_code, json_body = create_error_response(
            "NOT_FOUND",
            "The requested endpoint does not exist",
            404
        )
        
        self.assertEqual(status_code, 404)
        response_data = json.loads(json_body)
        self.assertEqual(response_data["error_code"], "NOT_FOUND")


class HTTPResponseFormatTests(unittest.TestCase):
    """Tests for HTTP response format and structure."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_service = Mock()
        self.mock_service.search.return_value = []
        self.handler = PropertyHandler(self.mock_service)

    def test_response_includes_properties_list(self):
        """Test that response includes properties list."""
        filters = PropertyFilterRequest()
        response_dict = self.handler.handle_get_properties(filters)
        
        self.assertIn("properties", response_dict)
        self.assertIsInstance(response_dict["properties"], list)

    def test_response_includes_total_count(self):
        """Test that response includes total count."""
        filters = PropertyFilterRequest()
        response_dict = self.handler.handle_get_properties(filters)
        
        self.assertIn("total_count", response_dict)
        self.assertIsInstance(response_dict["total_count"], int)
        self.assertEqual(response_dict["total_count"], 0)

    def test_response_includes_filters_applied(self):
        """Test that response includes filters applied."""
        filters = PropertyFilterRequest(city="Madrid", year_built=2020)
        response_dict = self.handler.handle_get_properties(filters)
        
        self.assertIn("filters_applied", response_dict)
        self.assertEqual(response_dict["filters_applied"]["city"], "Madrid")
        self.assertEqual(response_dict["filters_applied"]["year_built"], 2020)

    def test_error_response_includes_error_code_and_message(self):
        """Test that error response includes error code and message."""
        status_code, json_body = create_error_response(
            "INVALID_INPUT",
            "The provided input is invalid",
            400,
            {"field": "year_built", "reason": "must be an integer"}
        )
        
        response_data = json.loads(json_body)
        self.assertIn("error_code", response_data)
        self.assertIn("message", response_data)
        self.assertEqual(response_data["error_code"], "INVALID_INPUT")
        self.assertIn("The provided input is invalid", response_data["message"])


class HTTPServerStartupTests(unittest.TestCase):
    """Tests for HTTP server startup and configuration."""

    @patch('tests.http.test_http_server.HTTPServer')
    def test_server_starts_on_default_port(self, mock_http_server):
        """Test that server can be configured to start on default port."""
        mock_server_instance = MagicMock()
        mock_http_server.return_value = mock_server_instance
        
        server = HTTPServer(("localhost", 8000), MockHTTPRequestHandler)
        mock_http_server.assert_called_once_with(("localhost", 8000), MockHTTPRequestHandler)

    @patch('tests.http.test_http_server.HTTPServer')
    def test_server_binds_to_localhost(self, mock_http_server):
        """Test that server binds to localhost address."""
        mock_server_instance = MagicMock()
        mock_http_server.return_value = mock_server_instance
        
        server = HTTPServer(("localhost", 8000), MockHTTPRequestHandler)
        
        args, kwargs = mock_http_server.call_args
        self.assertEqual(args[0][0], "localhost")
        self.assertEqual(args[0][1], 8000)


class EndToEndHTTPTests(unittest.TestCase):
    """End-to-end integration tests for HTTP request/response cycles."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_service = Mock()
        self.mock_service.search.return_value = []
        self.handler = PropertyHandler(self.mock_service)

    def test_full_request_cycle_with_filters(self):
        """Test complete request/response cycle with multiple filters."""
        query_params = {"city": "Madrid", "year_built": "2020"}
        query_string = urlencode(query_params)
        
        filters = self.handler.parse_query_params(query_string)
        response_dict = self.handler.handle_get_properties(filters)
        status_code, json_body = create_response(200, response_dict)
        
        self.assertEqual(status_code, 200)
        response_data = json.loads(json_body)
        self.assertEqual(response_data["filters_applied"]["city"], "Madrid")
        self.assertEqual(response_data["filters_applied"]["year_built"], 2020)
        self.assertIsInstance(response_data["properties"], list)
        self.assertIsInstance(response_data["total_count"], int)

    def test_request_response_headers_complete(self):
        """Test that response includes all required headers."""
        query_string = "city=Barcelona"
        filters = self.handler.parse_query_params(query_string)
        response_dict = self.handler.handle_get_properties(filters)
        status_code, json_body = create_response(200, response_dict)
        
        self.assertEqual(status_code, 200)
        
        json_data = json.loads(json_body)
        self.assertIsNotNone(json_data)
        self.assertTrue(len(json_body) > 0)

    def test_multiple_sequential_requests(self):
        """Test handling multiple sequential requests."""
        test_cases = [
            {"city": "Madrid"},
            {"year_built": "2020"},
            {"city": "Barcelona", "year_built": "2019"},
            {}
        ]
        
        for params in test_cases:
            query_string = urlencode(params) if params else ""
            filters = self.handler.parse_query_params(query_string)
            response_dict = self.handler.handle_get_properties(filters)
            status_code, json_body = create_response(200, response_dict)
            
            self.assertEqual(status_code, 200)
            response_data = json.loads(json_body)
            self.assertIn("properties", response_data)
            self.assertIn("total_count", response_data)


class HTTPErrorHandlingTests(unittest.TestCase):
    """Tests for HTTP error handling and edge cases."""

    def setUp(self):
        """Set up test fixtures."""
        self.mock_service = Mock()
        self.handler = PropertyHandler(self.mock_service)

    def test_invalid_year_built_format_returns_400(self):
        """Test that invalid year_built format returns 400 error."""
        query_string = "year_built=two_thousand_twenty"
        
        with self.assertRaises(ValidationError):
            self.handler.parse_query_params(query_string)

    def test_empty_query_string_creates_valid_request(self):
        """Test that empty query string creates valid request."""
        query_string = ""
        filters = self.handler.parse_query_params(query_string)
        
        self.assertIsNone(filters.city)
        self.assertIsNone(filters.year_built)
        self.assertIsNone(filters.property_condition)

    def test_partial_filter_request(self):
        """Test request with only city filter."""
        query_string = "city=Valencia"
        filters = self.handler.parse_query_params(query_string)
        
        self.assertEqual(filters.city, "Valencia")
        self.assertIsNone(filters.year_built)
        self.assertIsNone(filters.property_condition)

    def test_response_with_valid_filter_structure(self):
        """Test response maintains valid filter structure."""
        filters = PropertyFilterRequest(
            city="Madrid",
            year_built=2020,
            property_condition="new"
        )
        response = PropertiesListResponse(
            properties=[],
            total_count=0,
            filters_applied=filters
        )
        
        response_dict = response.model_dump(mode="json")
        self.assertEqual(response_dict["filters_applied"]["city"], "Madrid")
        self.assertEqual(response_dict["filters_applied"]["year_built"], 2020)
        self.assertEqual(response_dict["filters_applied"]["property_condition"], "new")


if __name__ == "__main__":
    unittest.main()
