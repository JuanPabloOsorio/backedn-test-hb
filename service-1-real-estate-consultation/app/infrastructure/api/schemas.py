"""Pydantic models for API request and response validation."""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, field_validator, ConfigDict


class PropertyFilterRequest(BaseModel):
    """
    Pydantic model for incoming filter parameters.

    Allows filtering properties by property_condition, city, and/or year_built.
    All fields are optional to support partial filtering.
    """

    property_condition: Optional[str] = None
    city: Optional[str] = None
    year_built: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)


class PropertyResponse(BaseModel):
    """
    Pydantic model for property data in API responses.

    Represents the visible data per property as defined in the requirements.
    """

    address: str
    city: str
    status: str
    price: int
    description: str

    model_config = ConfigDict(from_attributes=True)

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str) -> str:
        """Validate that status is one of the allowed property statuses."""
        allowed_statuses = {"pre_venta", "en_venta", "vendido"}
        if v not in allowed_statuses:
            raise ValueError(
                f"Invalid status '{v}'. Must be one of: {', '.join(allowed_statuses)}"
            )
        return v


class PropertiesListResponse(BaseModel):
    """
    Response wrapper for property list endpoints.

    Contains the list of properties, total count, and the filters that were applied.
    """

    properties: List[PropertyResponse]
    total_count: int
    filters_applied: PropertyFilterRequest

    model_config = ConfigDict(from_attributes=True)


class ErrorResponse(BaseModel):
    """
    Standard error response model.

    Used for all error responses from the API to ensure consistent error handling.
    """

    error_code: str
    message: str
    details: Optional[Dict[str, Any]] = None

    model_config = ConfigDict(from_attributes=True)
