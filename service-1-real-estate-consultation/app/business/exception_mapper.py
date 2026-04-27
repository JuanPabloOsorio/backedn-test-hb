"""Exception mapper to convert domain and infrastructure errors to semantic application errors."""

import logging
import inspect
from typing import Optional

from pydantic import ValidationError as PydanticValidationError

from app.business.exceptions import (
    ApplicationError,
    InvalidFilterError,
    ValidationError,
    RepositoryError,
    DatabaseConnectionError,
    DatabaseQueryError,
    DatabaseIntegrityError,
    InternalServerError,
)


logger = logging.getLogger(__name__)


class ExceptionMapper:
    """Maps domain, infrastructure, and external exceptions to semantic ApplicationErrors."""

    @staticmethod
    def map_exception(exception: Exception) -> ApplicationError:
        """
        Map any exception to an ApplicationError with semantic error code and message.

        Handles:
        - Domain validation errors (ValueError from Property model)
        - Pydantic validation errors (from filter parsing)
        - SQLModel database errors
        - Generic infrastructure errors
        - Unexpected exceptions

        Logs all exceptions with origin information (file, line, function) for full tracking.

        Args:
            exception: Exception to map

        Returns:
            ApplicationError with semantic error_code, message, and status_code
        """
        # Get caller information for tracking
        frame = inspect.currentframe()
        caller_info = "unknown"
        if frame and frame.f_back:
            caller_frame = frame.f_back
            caller_info = f"{caller_frame.f_code.co_filename}:{caller_frame.f_lineno} in {caller_frame.f_code.co_name}()"

        # Already an ApplicationError - return as-is (already logged at creation)
        if isinstance(exception, ApplicationError):
            logger.info(
                f"ApplicationError re-raised: {exception.error_code} | {exception.message} | from {caller_info}"
            )
            return exception

        # Pydantic validation errors from filter parsing
        if isinstance(exception, PydanticValidationError):
            app_error = ExceptionMapper._handle_pydantic_error(exception)
            logger.warning(
                f"Pydantic validation error mapped: {app_error.error_code} | {str(exception)[:100]} | from {caller_info}"
            )
            return app_error

        # Domain model validation errors (ValueError from __post_init__)
        if isinstance(exception, ValueError):
            app_error = ExceptionMapper._handle_value_error(exception)
            logger.warning(
                f"Domain validation error mapped: {app_error.error_code} | {str(exception)} | from {caller_info}"
            )
            return app_error

        # SQLModel/SQLAlchemy database errors (SQLModel uses SQLAlchemy under the hood)
        error_class_name = type(exception).__name__
        error_module = type(exception).__module__ or ""

        if "sqlalchemy" in error_module or "sqlmodel" in error_module:
            app_error = ExceptionMapper._handle_sqlmodel_error(exception, error_class_name)
            logger.error(
                f"SQLModel database error mapped: {app_error.error_code} | {error_class_name}: {str(exception)[:100]} | from {caller_info}",
                exc_info=exception,
            )
            return app_error

        # MySQL/PyMySQL database errors
        if "mysql" in error_module:
            app_error = ExceptionMapper._handle_mysql_error(exception)
            logger.error(
                f"MySQL database error mapped: {app_error.error_code} | {str(exception)[:100]} | from {caller_info}",
                exc_info=exception,
            )
            return app_error

        # Generic fallback for unexpected errors
        app_error = InternalServerError(
            reason=str(exception),
            original_error=type(exception).__name__,
        )
        logger.exception(
            f"Unmapped exception caught and mapped to INTERNAL_SERVER_ERROR | {type(exception).__name__}: {str(exception)[:100]} | from {caller_info}"
        )
        return app_error

    @staticmethod
    def _handle_pydantic_error(error: PydanticValidationError) -> ApplicationError:
        """
        Map Pydantic validation errors from filter parsing.

        Converts Pydantic's validation error details to semantic InvalidFilterError.

        Args:
            error: PydanticValidationError from filter validation

        Returns:
            InvalidFilterError with field name and reason
        """
        if error.error_count() > 0:
            first_error = error.errors()[0]
            field_name = first_error.get("loc", (None,))[0]
            error_type = first_error.get("type", "")

            if field_name == "year_built":
                if "int_parsing" in error_type or "int_type" in error_type:
                    return InvalidFilterError("year_built", "must be an integer")
                return InvalidFilterError("year_built", str(first_error.get("msg", "invalid value")))
            elif field_name == "city":
                return InvalidFilterError("city", str(first_error.get("msg", "invalid value")))
            elif field_name == "property_condition":
                return InvalidFilterError("property_condition", str(first_error.get("msg", "invalid value")))
            else:
                return InvalidFilterError(str(field_name), str(first_error.get("msg", "invalid value")))

        return InvalidFilterError("unknown", "validation failed")

    @staticmethod
    def _handle_value_error(error: ValueError) -> ApplicationError:
        """
        Map domain model validation errors.

        Catches ValueError from Property model validation (address, city, etc.).

        Args:
            error: ValueError from domain model __post_init__

        Returns:
            ValidationError with field name and reason
        """
        error_message = str(error).lower()

        if "address" in error_message and "empty" in error_message:
            return ValidationError("address", error_message)
        elif "city" in error_message and "empty" in error_message:
            return ValidationError("city", error_message)
        elif "description" in error_message and "empty" in error_message:
            return ValidationError("description", error_message)
        elif "sale_price" in error_message:
            return ValidationError("sale_price", error_message)
        elif "year_built" in error_message:
            return ValidationError("year_built", error_message)
        else:
            return ValidationError("unknown", str(error))

    @staticmethod
    def _handle_sqlmodel_error(error: Exception, error_class_name: str) -> ApplicationError:
        """
        Map SQLModel/SQLAlchemy database errors.

        Handles connection errors, integrity errors, query errors, etc. without direct imports.

        Args:
            error: SQLModel/SQLAlchemy error
            error_class_name: Name of the exception class

        Returns:
            Appropriate ApplicationError based on error type
        """
        error_message = str(error).lower()

        # Connection errors
        if "operational" in error_class_name or "connection" in error_message:
            return DatabaseConnectionError(reason=str(error))

        # Integrity constraint errors
        if "integrity" in error_class_name or "constraint" in error_message or "duplicate" in error_message:
            return DatabaseIntegrityError(reason=str(error))

        # Programming/syntax errors
        if "programming" in error_class_name or "syntax" in error_message:
            return DatabaseQueryError(operation="query_execution", reason=str(error))

        # Generic SQLAlchemy error
        if "sqlalchemy" in error_class_name.lower() or "database" in error_message:
            return DatabaseQueryError(operation="database_query", reason=str(error))

        # Fallback
        return RepositoryError(
            operation="database_operation",
            reason=str(error),
            original_error=error_class_name,
        )

    @staticmethod
    def _handle_mysql_error(error: Exception) -> ApplicationError:
        """
        Map MySQL-specific errors.

        Args:
            error: MySQL connector error

        Returns:
            Appropriate ApplicationError based on error type
        """
        error_message = str(error).lower()

        if "connection" in error_message or "lost" in error_message:
            return DatabaseConnectionError(reason=str(error))
        elif "integrity" in error_message or "constraint" in error_message:
            return DatabaseIntegrityError(reason=str(error))
        else:
            return DatabaseQueryError(operation="mysql_query", reason=str(error))
