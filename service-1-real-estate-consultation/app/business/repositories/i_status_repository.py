"""Interface for status data access operations."""

from abc import ABC, abstractmethod
from typing import Optional

from app.infrastructure.database.models import StatusDB


class IStatusRepository(ABC):
    """Abstract interface for status repository operations."""

    @abstractmethod
    def get_by_id(self, status_id: int) -> Optional[StatusDB]:
        """
        Get status by ID.

        Args:
            status_id: Status ID

        Returns:
            StatusDB if found, None otherwise
        """
        pass

    @abstractmethod
    def get_all(self) -> list[StatusDB]:
        """
        Get all statuses.

        Returns:
            List of StatusDB instances
        """
        pass

    @abstractmethod
    def get_by_name(self, name: str) -> Optional[StatusDB]:
        """
        Get a status by its unique name.

        Args:
            name: Status name

        Returns:
            StatusDB if found, None otherwise
        """
        pass

    @abstractmethod
    def get_by_names(self, names: list[str]) -> list[StatusDB]:
        """
        Get statuses by a list of names.

        Args:
            names: List of status names

        Returns:
            List of StatusDB instances matching the names
        """
        pass
