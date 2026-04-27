"""HTTP request handler for property REST endpoints using Python standard library."""

import json
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse

from app.infrastructure.api.handlers import PropertyHandler, create_error_response
from app.business.services import PropertyService
from app.infrastructure.database.repositories import PropertyRepository, StatusRepository, StatusHistoryRepository
from app.infrastructure.database.connection import get_session
from app.business.exception_mapper import ExceptionMapper


class PropertyRequestHandler(BaseHTTPRequestHandler):
    """Handler for HTTP requests to property endpoints."""

    def do_GET(self) -> None:
        """Handle GET requests."""
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        query_string = parsed_path.query or ""

        # Route handling: accept both /property and /properties for compatibility
        if path in ("/property", "/properties"):
            self._handle_get_property(query_string)
        else:
            self._handle_404()

    def do_OPTIONS(self) -> None:
        """Handle CORS preflight requests."""
        self.send_response(204)
        # Allow only the static server origin
        self.send_header("Access-Control-Allow-Origin", "http://localhost:9000")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Max-Age", "3600")
        self.end_headers()

    def _handle_get_property(self, query_string: str) -> None:
        """Handle GET /property request."""
        session = None
        try:
            # Get a fresh database session
            session = get_session()

            # Create repositories per request
            property_repository = PropertyRepository(session)
            status_repository = StatusRepository(session)
            status_history_repository = StatusHistoryRepository(session)
            
            # Create service with injected dependencies
            property_service = PropertyService(
                property_repository,
                status_repository,
                status_history_repository,
            )

            handler = PropertyHandler(property_service)

            # Parse query parameters
            filters = handler.parse_query_params(query_string)

            # Get properties
            response_dict = handler.handle_get_properties(filters)

            # Send successful response
            self._send_json_response(200, response_dict)

        except Exception as e:
            # All exceptions flow through the mapper for centralized logging
            app_error = ExceptionMapper.map_exception(e)
            
            # Remove origin from details for API response (keep it for internal logging only)
            error_details = app_error.details.copy() if app_error.details else {}
            error_details.pop("origin", None)
            
            status_code, json_body = create_error_response(
                error_code=app_error.error_code,
                message=app_error.message,
                status_code=app_error.status_code,
                details=error_details if error_details else None,
            )
            self._send_json_response(app_error.status_code, json.loads(json_body))
        finally:
            # Ensure session is closed
            if session:
                session.close()

    def _handle_404(self) -> None:
        """Handle 404 for unknown paths."""
        status_code, json_body = create_error_response(
            error_code="NOT_FOUND",
            message="Endpoint not found",
            status_code=404,
        )
        self._send_json_response(status_code, json.loads(json_body))

    def _send_json_response(self, status_code: int, body: dict) -> None:
        """
        Send a JSON response.

        Args:
            status_code: HTTP status code
            body: Response body as dictionary
        """
        try:
            # Prepare headers
            self.send_response(status_code)
            self.send_header("Access-Control-Allow-Origin", "http://localhost:9000")
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            # end_headers may attempt to write; guard against client disconnects
            try:
                self.end_headers()
            except BrokenPipeError:
                # Client closed connection while sending headers
                return

            json_body = json.dumps(body, ensure_ascii=False)
            try:
                self.wfile.write(json_body.encode("utf-8"))
            except BrokenPipeError:
                # Client closed connection before or during body write — ignore
                return
        except BrokenPipeError:
            # Catch any other broken-pipe that may occur
            return
        except Exception:
            # Swallow socket errors that occur when client disconnects abruptly.
            # Let higher-level exception mapper handle/log unexpected issues.
            return

    def log_message(self, format: str, *args) -> None:
        """Override default logging to use logger."""
        # Suppress default BaseHTTPRequestHandler logging
        pass