"""HTTP handlers for property REST endpoints using Python standard library."""

import json
from typing import Tuple, Dict, Any, Optional
from urllib.parse import parse_qs

from pydantic import ValidationError

from app.infrastructure.api.schemas import (
    PropertyFilterRequest,
    PropertiesListResponse,
    PropertyResponse,
    ErrorResponse,
)
from app.business.services import PropertyService
from app.business.repositories import IPropertyRepository
from app.domain.property import PropertyFilters


class PropertyHandler:
    """Handler for property-related HTTP requests."""

    def __init__(self, property_service: PropertyService) -> None:
        """
        Initialize handler with property service dependency.

        Args:
            property_service: PropertyService instance for business logic
        """
        self.property_service = property_service

    def parse_query_params(self, query_string: str) -> PropertyFilterRequest:
        """
        Parse URL query string into a PropertyFilterRequest filter object.

        Converts query parameters to appropriate types and validates using Pydantic.

        Args:
            query_string: URL query string (e.g., "city=Madrid&year_built=2020&property_condition=new")

        Returns:
            PropertyFilterRequest: Validated filter request object

        Raises:
            ValidationError: If query parameters don't match schema requirements
        """
        parsed = parse_qs(query_string)

        filters: Dict[str, Any] = {}

        if "property_condition" in parsed:
            filters["property_condition"] = parsed["property_condition"][0]

        if "city" in parsed:
            filters["city"] = parsed["city"][0]

        if "year_built" in parsed:
            try:
                filters["year_built"] = int(parsed["year_built"][0])
            except (ValueError, IndexError):
                raise ValidationError.from_exception_data(
                    title="PropertyFilterRequest",
                    line_errors=[
                        {
                            "type": "int_parsing",
                            "loc": ("year_built",),
                            "msg": "Invalid year_built: must be an integer", # pyright: ignore[reportArgumentType]
                            "input": parsed["year_built"][0] if parsed.get("year_built") else None,
                        }
                    ],
                )

        return PropertyFilterRequest(**filters)

    def handle_get_properties(self, filters: PropertyFilterRequest) -> dict:
        """
        Business logic for fetching properties matching the given filters.

        Uses PropertyService to search properties and converts results to response format.
        Catches ApplicationErrors and returns semantic error responses.

        Args:
            filters: PropertyFilterRequest containing optional filter criteria

        Returns:
            dict: PropertiesListResponse converted to dictionary

        Raises:
            ApplicationError: Mapped errors with semantic error_code and status_code
        """
        from app.business.exceptions import NoResultsError
        
        # Convert API filter request to domain model
        domain_filters = PropertyFilters(
            condition=filters.property_condition,
            year_built=filters.year_built,
            city=filters.city,
        )

        try:
            # Use service to search properties (may raise ApplicationError)
            properties = self.property_service.search(domain_filters)
        except NoResultsError:
            # No results found - return empty response
            properties = []

        # Convert domain models to response models
        property_responses = [
            PropertyResponse(
                address=prop.address,
                city=prop.city,
                status=prop.status.value,
                price=int(prop.sale_price),
                description=prop.description,
            )
            for prop in properties
        ]

        response = PropertiesListResponse(
            properties=property_responses,
            total_count=len(property_responses),
            filters_applied=filters,
        )
        return self.to_response_dict(response)

    @staticmethod
    def to_response_dict(response: PropertiesListResponse) -> dict:
        """
        Convert PropertiesListResponse schema to JSON-serializable dictionary.

        Uses Pydantic's model_dump() for proper serialization.

        Args:
            response: PropertiesListResponse object

        Returns:
            dict: JSON-serializable dictionary representation
        """
        return response.model_dump(mode="json")


def create_response(status_code: int, body: dict) -> Tuple[int, str]:
    """
    Create an HTTP response with proper headers and body.

    Args:
        status_code: HTTP status code (200, 400, 500, etc.)
        body: Response body as dictionary

    Returns:
        tuple: (status_code, json_body_string)
    """
    json_body = json.dumps(body, ensure_ascii=False)
    return status_code, json_body


def create_error_response(
    error_code: str, message: str, status_code: int, details: Optional[Dict[str, Any]] = None
) -> Tuple[int, str]:
    """
    Create a standardized error response.

    Converts ErrorResponse schema to JSON and packages with HTTP status code.

    Args:
        error_code: Machine-readable error code (e.g., "INVALID_INPUT")
        message: Human-readable error message
        status_code: HTTP status code (400, 500, etc.)
        details: Optional error details dictionary

    Returns:
        tuple: (status_code, json_error_body_string)
    """
    error_response = ErrorResponse(error_code=error_code, message=message, details=details)
    error_dict = error_response.model_dump(mode="json")
    json_body = json.dumps(error_dict, ensure_ascii=False)
    return status_code, json_body

