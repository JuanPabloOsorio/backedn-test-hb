"""Interface for property data access operations."""

from abc import ABC, abstractmethod
from typing import Optional

from app.domain.property import PropertyFilters
from app.infrastructure.database.models import PropertyDB


class IPropertyRepository(ABC):
    """Abstract interface for property repository operations."""

    @abstractmethod
    def get_by_id(self, property_id: int) -> Optional[PropertyDB]:
        """
        Get property by ID.

        Args:
            property_id: Property ID

        Returns:
            PropertyDB if found, None otherwise
        """
        pass

    @abstractmethod
    def get_all(self, filters: Optional[PropertyFilters] = None) -> list[PropertyDB]:
        """
        Get all properties, optionally filtered.

        Args:
            filters: Optional PropertyFilters for year_built, city, condition

        Returns:
            List of PropertyDB instances
        """
        pass

    @abstractmethod
    def create(self, property: PropertyDB) -> PropertyDB:
        """
        Create a new property.

        Args:
            property: PropertyDB instance to create

        Returns:
            Created PropertyDB with ID
        """
        pass

    @abstractmethod
    def update(self, property_id: int, property: PropertyDB) -> Optional[PropertyDB]:
        """
        Update an existing property.

        Args:
            property_id: Property ID to update
            property: Updated PropertyDB instance

        Returns:
            Updated PropertyDB if found, None otherwise
        """
        pass

    @abstractmethod
    def delete(self, property_id: int) -> bool:
        """
        Delete a property by ID.

        Args:
            property_id: Property ID to delete

        Returns:
            True if deleted, False if not found
        """
        pass
