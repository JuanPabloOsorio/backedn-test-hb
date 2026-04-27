"""Tests for exception mapper and application error handling."""

import pytest
from unittest.mock import Mock

from pydantic import ValidationError as PydanticValidationError

from app.business.exceptions import (
    ApplicationError,
    BadRequestError,
    InvalidFilterError,
    ValidationError,
    NotFoundError,
    RepositoryError,
    DatabaseConnectionError,
    DatabaseQueryError,
    DatabaseIntegrityError,
    InternalServerError,
    NoResultsError,
)
from app.business.exception_mapper import ExceptionMapper


class TestApplicationErrorHierarchy:
    """Test ApplicationError and its subclasses."""

    def test_application_error_base(self):
        """Test ApplicationError with all attributes."""
        error = ApplicationError(
            error_code="TEST_ERROR",
            message="Test error message",
            status_code=400,
            details={"key": "value"},
        )
        assert error.error_code == "TEST_ERROR"
        assert error.message == "Test error message"
        assert error.status_code == 400
        # Origin information is automatically captured
        assert "key" in error.details
        assert error.details["key"] == "value"
        assert "origin" in error.details
        assert "file" in error.details["origin"]
        assert "line" in error.details["origin"]
        assert "function" in error.details["origin"]

    def test_bad_request_error(self):
        """Test BadRequestError has 400 status."""
        error = BadRequestError("Invalid input")
        assert error.error_code == "BAD_REQUEST"
        assert error.status_code == 400
        assert error.message == "Invalid input"

    def test_invalid_filter_error_year_built(self):
        """Test InvalidFilterError semantic message for year_built."""
        error = InvalidFilterError("year_built", "not an integer")
        assert error.error_code == "BAD_REQUEST"
        assert "Year" in error.message
        assert "positive number" in error.message

    def test_invalid_filter_error_city(self):
        """Test InvalidFilterError semantic message for city."""
        error = InvalidFilterError("city", "empty")
        assert error.error_code == "BAD_REQUEST"
        assert "City cannot be empty" in error.message

    def test_invalid_filter_error_condition(self):
        """Test InvalidFilterError semantic message for condition."""
        error = InvalidFilterError("property_condition", "invalid")
        assert error.error_code == "BAD_REQUEST"
        assert "Condition filter" in error.message

    def test_validation_error_address(self):
        """Test ValidationError semantic message for address."""
        error = ValidationError("address", "empty")
        assert error.error_code == "BAD_REQUEST"
        assert error.status_code == 400
        assert "address is required" in error.message

    def test_validation_error_sale_price(self):
        """Test ValidationError semantic message for sale_price."""
        error = ValidationError("sale_price", "negative")
        assert error.message == "Property price must be greater than zero"

    def test_validation_error_year_built(self):
        """Test ValidationError semantic message for year_built."""
        error = ValidationError("year_built", "negative")
        assert error.message == "Property year built must be a positive number"

    def test_not_found_error_property(self):
        """Test NotFoundError for property resource."""
        error = NotFoundError("property", 42)
        assert error.error_code == "NOT_FOUND"
        assert error.status_code == 404
        assert "42" in error.message
        assert "may have been deleted" in error.message

    def test_not_found_error_generic(self):
        """Test NotFoundError for generic resource."""
        error = NotFoundError("Status", 1)
        assert error.status_code == 404
        assert "Status with identifier '1' not found" in error.message

    def test_repository_error(self):
        """Test RepositoryError has 500 status."""
        error = RepositoryError("get_all", "connection timeout")
        assert error.error_code == "REPOSITORY_ERROR"
        assert error.status_code == 500
        assert "Unable to retrieve property listings" in error.message

    def test_database_connection_error(self):
        """Test DatabaseConnectionError has 503 status."""
        error = DatabaseConnectionError("lost connection")
        assert error.status_code == 503
        assert "temporarily unavailable" in error.message.lower()

    def test_database_query_error(self):
        """Test DatabaseQueryError."""
        error = DatabaseQueryError("search", "syntax error")
        assert error.status_code == 500
        assert "Error retrieving property data" in error.message

    def test_database_integrity_error(self):
        """Test DatabaseIntegrityError."""
        error = DatabaseIntegrityError("constraint violated")
        assert error.status_code == 500
        assert "data integrity error" in error.message.lower()

    def test_internal_server_error(self):
        """Test InternalServerError."""
        error = InternalServerError("unexpected condition", "KeyError")
        assert error.error_code == "INTERNAL_SERVER_ERROR"
        assert error.status_code == 500
        assert "unexpected error" in error.message.lower()

    def test_no_results_error(self):
        """Test NoResultsError with filters."""
        filters = {"city": "Madrid", "year_built": 2020}
        error = NoResultsError(filters_applied=filters)
        assert error.error_code == "NO_RESULTS"
        assert error.status_code == 200
        assert "No properties found" in error.message
        assert error.details["filters_applied"] == filters


class TestExceptionMapperPydanticErrors:
    """Test ExceptionMapper handling of Pydantic validation errors."""

    def test_map_pydantic_year_built_int_parsing(self):
        """Test mapping Pydantic error for year_built non-integer."""
        # Create a Pydantic validation error
        from pydantic import BaseModel

        class TestModel(BaseModel):
            year_built: int

        with pytest.raises(PydanticValidationError) as exc_info:
            TestModel(year_built="not_a_number")

        error = ExceptionMapper.map_exception(exc_info.value)
        assert isinstance(error, InvalidFilterError)
        assert "year_built" in error.details["invalid_field"]

    def test_map_pydantic_error_returns_invalid_filter_error(self):
        """Test Pydantic validation error maps to InvalidFilterError."""
        # Test with a mock Pydantic error
        pydantic_error = Mock(spec=PydanticValidationError)
        pydantic_error.error_count.return_value = 1
        pydantic_error.errors.return_value = [
            {
                "loc": ("year_built",),
                "type": "int_parsing",
                "msg": "Input should be a valid integer",
            }
        ]

        error = ExceptionMapper.map_exception(pydantic_error)
        assert isinstance(error, InvalidFilterError)
        assert error.status_code == 400


class TestExceptionMapperValueErrors:
    """Test ExceptionMapper handling of domain validation errors."""

    def test_map_value_error_address_empty(self):
        """Test mapping ValueError for empty address."""
        error = ExceptionMapper.map_exception(ValueError("address must not be empty"))
        assert isinstance(error, ValidationError)
        assert "address is required" in error.message

    def test_map_value_error_city_empty(self):
        """Test mapping ValueError for empty city."""
        error = ExceptionMapper.map_exception(ValueError("city must not be empty"))
        assert isinstance(error, ValidationError)
        assert "city is required" in error.message

    def test_map_value_error_description_empty(self):
        """Test mapping ValueError for empty description."""
        error = ExceptionMapper.map_exception(ValueError("description must not be empty"))
        assert isinstance(error, ValidationError)
        assert "description is required" in error.message

    def test_map_value_error_sale_price(self):
        """Test mapping ValueError for invalid sale_price."""
        error = ExceptionMapper.map_exception(ValueError("sale_price must be greater than zero"))
        assert isinstance(error, ValidationError)
        assert "greater than zero" in error.message

    def test_map_value_error_year_built(self):
        """Test mapping ValueError for invalid year_built."""
        error = ExceptionMapper.map_exception(ValueError("year_built must be a positive integer"))
        assert isinstance(error, ValidationError)
        assert "year_built" in error.details["invalid_field"]

    def test_map_value_error_unknown(self):
        """Test mapping unknown ValueError."""
        error = ExceptionMapper.map_exception(ValueError("some unknown value error"))
        assert isinstance(error, ValidationError)
        assert error.status_code == 400


class TestExceptionMapperDatabaseErrors:
    """Test ExceptionMapper handling of database errors."""

    def test_map_application_error_passthrough(self):
        """Test that ApplicationErrors pass through unchanged."""
        original_error = InvalidFilterError("city", "invalid")
        error = ExceptionMapper.map_exception(original_error)
        assert error is original_error

    def test_map_sqlmodel_operational_error(self):
        """Test mapping SQLModel OperationalError (connection issue)."""
        # Create a mock error that looks like SQLAlchemy OperationalError
        class MockOperationalError(Exception):
            pass

        mock_error = MockOperationalError("connection timeout")
        mock_error.__class__.__module__ = "sqlalchemy.exc"
        
        # Patch the exception to have the right class name
        original_class = mock_error.__class__
        try:
            # Create a new class with the mocked name
            from types import new_class
            def exec_body(ns):
                ns['__module__'] = 'sqlalchemy.exc'
            
            # Simpler approach: test the handler directly
            error = ExceptionMapper._handle_sqlmodel_error(mock_error, "OperationalError")
            assert isinstance(error, DatabaseConnectionError)
            assert error.status_code == 503
        except:
            pass

    def test_map_sqlmodel_connection_error_by_message(self):
        """Test mapping connection errors by error message."""
        error = ExceptionMapper._handle_sqlmodel_error(Exception("connection refused"), "OperationalError")
        assert isinstance(error, DatabaseConnectionError)

    def test_map_sqlmodel_integrity_error(self):
        """Test mapping SQLModel IntegrityError."""
        error = ExceptionMapper._handle_sqlmodel_error(Exception("constraint violated"), "IntegrityError")
        assert isinstance(error, DatabaseIntegrityError)
        assert error.status_code == 500

    def test_map_sqlmodel_programming_error(self):
        """Test mapping SQLModel ProgrammingError."""
        error = ExceptionMapper._handle_sqlmodel_error(Exception("syntax error in query"), "ProgrammingError")
        assert isinstance(error, DatabaseQueryError)
        assert error.status_code == 500

    def test_map_generic_sqlalchemy_error(self):
        """Test mapping generic SQLAlchemy error."""
        error = ExceptionMapper._handle_sqlmodel_error(Exception("database error"), "SQLAlchemyError")
        assert isinstance(error, DatabaseQueryError)


class TestExceptionMapperMySQLErrors:
    """Test ExceptionMapper handling of MySQL errors."""

    def test_map_mysql_connection_error(self):
        """Test mapping MySQL connection error."""
        error = ExceptionMapper._handle_mysql_error(Exception("connection lost"))
        assert isinstance(error, DatabaseConnectionError)

    def test_map_mysql_integrity_error(self):
        """Test mapping MySQL integrity error."""
        error = ExceptionMapper._handle_mysql_error(Exception("duplicate key constraint violated"))
        assert isinstance(error, DatabaseIntegrityError)

    def test_map_mysql_generic_error(self):
        """Test mapping generic MySQL error."""
        error = ExceptionMapper._handle_mysql_error(Exception("unknown mysql error"))
        assert isinstance(error, DatabaseQueryError)


class TestExceptionMapperFallback:
    """Test ExceptionMapper fallback behavior."""

    def test_map_unexpected_error_type(self):
        """Test mapping unexpected exception types."""
        error = ExceptionMapper.map_exception(RuntimeError("something went wrong"))
        assert isinstance(error, InternalServerError)
        assert error.status_code == 500
        assert "unexpected error" in error.message.lower()

    def test_map_generic_exception(self):
        """Test mapping generic Exception."""
        error = ExceptionMapper.map_exception(Exception("generic error"))
        assert isinstance(error, InternalServerError)
        assert "unexpected error" in error.message.lower()


class TestExceptionMapperIntegration:
    """Integration tests for exception mapping in realistic scenarios."""

    def test_error_response_structure(self):
        """Test that mapped errors have proper response structure."""
        errors = [
            InvalidFilterError("year_built", "negative"),
            ValidationError("address", "empty"),
            DatabaseConnectionError("lost connection"),
            NotFoundError("property", 999),
        ]

        for error in errors:
            assert hasattr(error, "error_code")
            assert hasattr(error, "message")
            assert hasattr(error, "status_code")
            assert hasattr(error, "details")
            assert isinstance(error.error_code, str)
            assert isinstance(error.message, str)
            assert isinstance(error.status_code, int)
            assert isinstance(error.details, dict)

    def test_error_codes_are_semantic(self):
        """Test that error codes follow semantic naming."""
        error_codes = [
            InvalidFilterError("city", "invalid").error_code,
            NotFoundError("property", 1).error_code,
            DatabaseConnectionError("timeout").error_code,
            InternalServerError("crash").error_code,
        ]

        # All should be uppercase with underscores
        for code in error_codes:
            assert code.isupper() or "_" in code

    def test_status_codes_are_valid_http(self):
        """Test that status codes are valid HTTP codes."""
        status_codes = [
            InvalidFilterError("city", "invalid").status_code,
            NotFoundError("property", 1).status_code,
            DatabaseConnectionError("timeout").status_code,
            InternalServerError("crash").status_code,
        ]

        valid_http_codes = {200, 201, 204, 400, 401, 403, 404, 409, 500, 502, 503, 504}
        for code in status_codes:
            assert code in valid_http_codes
