"""Business layer exception hierarchy for Clean Architecture error handling."""

import logging
import inspect
from typing import Optional, Any, Dict


logger = logging.getLogger(__name__)


class ApplicationError(Exception):
    """
    Base exception for all application-level errors.
    
    Maps domain and infrastructure errors to semantic, user-friendly messages.
    """

    def __init__(
        self,
        error_code: str,
        message: str,
        status_code: int = 500,
        details: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Initialize ApplicationError with semantic error information.

        Args:
            error_code: Machine-readable error code (e.g., "PROPERTY_NOT_FOUND")
            message: User-friendly error message
            status_code: HTTP status code (400, 404, 500, etc.)
            details: Optional error details dictionary for debugging/logging
        """
        self.error_code = error_code
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        
        # Capture origin information (file, line, function) for tracking
        frame = inspect.currentframe()
        if frame and frame.f_back:
            caller_frame = frame.f_back
            self.origin_file = caller_frame.f_code.co_filename
            self.origin_line = caller_frame.f_lineno
            self.origin_function = caller_frame.f_code.co_name
            # Store in details for logging
            self.details.setdefault("origin", {})
            self.details["origin"] = {
                "file": self.origin_file,
                "line": self.origin_line,
                "function": self.origin_function,
            }
        
        super().__init__(self.message)


class BadRequestError(ApplicationError):
    """400 Bad Request - Invalid input parameters or malformed requests."""

    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(
            error_code="BAD_REQUEST",
            message=message,
            status_code=400,
            details=details,
        )


class InvalidFilterError(BadRequestError):
    """Bad request specific to invalid filter parameters."""

    def __init__(self, field_name: str, reason: str) -> None:
        details = {"invalid_field": field_name, "reason": reason}
        if field_name == "year_built":
            message = f"Invalid search filter: Year must be a positive number, got '{reason}'"
        elif field_name == "city":
            message = f"Invalid search filter: City cannot be empty"
        elif field_name == "property_condition":
            message = f"Invalid search filter: Condition filter is invalid: {reason}"
        else:
            message = f"Invalid search filter '{field_name}': {reason}"
        super().__init__(message=message, details=details)


class ValidationError(BadRequestError):
    """Bad request due to property validation failure."""

    def __init__(self, field_name: str, reason: str) -> None:
        details = {"invalid_field": field_name, "reason": reason}
        if field_name == "address":
            message = "Property address is required and cannot be empty"
        elif field_name == "city":
            message = "Property city is required and cannot be empty"
        elif field_name == "description":
            message = "Property description is required and cannot be empty"
        elif field_name == "sale_price":
            message = "Property price must be greater than zero"
        elif field_name == "year_built":
            message = "Property year built must be a positive number"
        else:
            message = f"Property validation failed for '{field_name}': {reason}"
        super().__init__(message=message, details=details)


class NoResultsError(ApplicationError):
    """200 OK with empty results - No properties match the search criteria."""

    def __init__(self, filters_applied: Optional[Dict[str, Any]] = None) -> None:
        details = {"filters_applied": filters_applied or {}}
        message = "No properties found matching your search criteria. Try adjusting your filters."
        super().__init__(
            error_code="NO_RESULTS",
            message=message,
            status_code=200,
            details=details,
        )


class NotFoundError(ApplicationError):
    """404 Not Found - Requested resource does not exist."""

    def __init__(self, resource_type: str, identifier: Any) -> None:
        details = {"resource_type": resource_type, "identifier": str(identifier)}
        if resource_type.lower() == "property":
            message = f"Property with ID {identifier} not found. It may have been deleted."
        else:
            message = f"{resource_type} with identifier '{identifier}' not found"
        super().__init__(
            error_code="NOT_FOUND",
            message=message,
            status_code=404,
            details=details,
        )


class RepositoryError(ApplicationError):
    """500 Internal Server Error - Database or repository operation failed."""

    def __init__(self, operation: str, reason: str, original_error: Optional[str] = None) -> None:
        details = {
            "operation": operation,
            "reason": reason,
            "original_error": original_error,
        }
        message = "Unable to retrieve property listings. Please try again later."
        super().__init__(
            error_code="REPOSITORY_ERROR",
            message=message,
            status_code=500,
            details=details,
        )


class DatabaseConnectionError(RepositoryError):
    """Database connection error - service temporarily unavailable."""

    def __init__(self, reason: str) -> None:
        super().__init__(
            operation="database_connection",
            reason=reason,
            original_error=reason,
        )
        self.message = "Property listing service is temporarily unavailable. Please try again in a moment."
        self.error_code = "SERVICE_UNAVAILABLE"
        self.status_code = 503


class DatabaseQueryError(RepositoryError):
    """Database query execution error."""

    def __init__(self, operation: str, reason: str) -> None:
        super().__init__(
            operation=operation,
            reason=reason,
            original_error=reason,
        )
        self.message = "Error retrieving property data. Please try again later."


class DatabaseIntegrityError(RepositoryError):
    """Database data integrity error (constraint violation, etc.)."""

    def __init__(self, reason: str) -> None:
        super().__init__(
            operation="data_integrity",
            reason=reason,
            original_error=reason,
        )
        self.message = "Property data integrity error. Please contact support if this persists."


class InternalServerError(ApplicationError):
    """500 Internal Server Error - Unexpected application error."""

    def __init__(self, reason: str, original_error: Optional[str] = None) -> None:
        details = {
            "reason": reason,
            "original_error": original_error,
        }
        message = "An unexpected error occurred while processing your request. Please try again later."
        super().__init__(
            error_code="INTERNAL_SERVER_ERROR",
            message=message,
            status_code=500,
            details=details,
        )
