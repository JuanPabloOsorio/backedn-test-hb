"""Interface for status history data access operations."""

from abc import ABC, abstractmethod
from typing import Optional

from app.infrastructure.database.models import StatusHistoryDB


class IStatusHistoryRepository(ABC):
    """Abstract interface for status history repository operations."""

    @abstractmethod
    def get_by_property_id(self, property_id: int) -> list[StatusHistoryDB]:
        """
        Get all status history entries for a property.

        Args:
            property_id: Property ID

        Returns:
            List of StatusHistoryDB instances
        """
        pass

    @abstractmethod
    def get_by_id(self, history_id: int) -> Optional[StatusHistoryDB]:
        """
        Get status history entry by ID.

        Args:
            history_id: Status history ID

        Returns:
            StatusHistoryDB if found, None otherwise
        """
        pass

    @abstractmethod
    def create(self, history: StatusHistoryDB) -> StatusHistoryDB:
        """
        Create a new status history entry.

        Args:
            history: StatusHistoryDB instance to create

        Returns:
            Created StatusHistoryDB with ID
        """
        pass

    @abstractmethod
    def get_latest_for_property(self, property_id: int) -> Optional[StatusHistoryDB]:
        """
        Get the latest status history entry for a single property.

        Args:
            property_id: Property ID

        Returns:
            Latest StatusHistoryDB if present, otherwise None
        """
        pass

    @abstractmethod
    def get_latest_for_properties(self, property_ids: list[int]) -> dict[int, StatusHistoryDB]:
        """
        Get the latest status history entry for multiple properties efficiently.

        Args:
            property_ids: List of property IDs

        Returns:
            Dict mapping property_id -> latest StatusHistoryDB
        """
        pass

    @abstractmethod
    def get_latest_by_status_id(self, status_id: int) -> dict[int, StatusHistoryDB]:
        """
        Get the latest status history entry for all properties with a specific status_id.

        Used for filtering properties by their current status.

        Args:
            status_id: Status ID to filter by

        Returns:
            Dict mapping property_id -> latest StatusHistoryDB for properties with that status
        """
        pass
