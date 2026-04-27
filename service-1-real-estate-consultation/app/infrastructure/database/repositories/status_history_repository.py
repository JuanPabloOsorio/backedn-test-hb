"""Status history repository implementation using SQLModel ORM."""

from typing import Optional, Dict, List

from sqlalchemy import func
from sqlmodel import Session, select

from app.business.repositories import IStatusHistoryRepository
from app.infrastructure.database.models import StatusHistoryDB


class StatusHistoryRepository(IStatusHistoryRepository):
    """SQLModel-based implementation of status history repository."""

    def __init__(self, session: Session):
        """
        Initialize status history repository.

        Args:
            session: SQLModel session instance for database operations
        """
        self.session = session

    def get_by_property_id(self, property_id: int) -> List[StatusHistoryDB]:
        """
        Get all status history entries for a property.

        Args:
            property_id: Property ID

        Returns:
            List of StatusHistoryDB instances
        """
        try:
            statement = select(StatusHistoryDB).where(
                StatusHistoryDB.property_id == property_id
            )
            return self.session.exec(statement).all()
        except Exception:
            return []

    def get_by_id(self, history_id: int) -> Optional[StatusHistoryDB]:
        """
        Get status history entry by ID.

        Args:
            history_id: Status history ID

        Returns:
            StatusHistoryDB if found, None otherwise
        """
        try:
            statement = select(StatusHistoryDB).where(StatusHistoryDB.id == history_id)
            return self.session.exec(statement).first()
        except Exception:
            return None

    def create(self, history: StatusHistoryDB) -> StatusHistoryDB:
        """
        Create a new status history entry.

        Args:
            history: StatusHistoryDB instance to create

        Returns:
            Created StatusHistoryDB with ID
        """
        try:
            self.session.add(history)
            self.session.commit()
            self.session.refresh(history)
            return history
        except Exception:
            self.session.rollback()
            raise

    def get_latest_for_property(self, property_id: int) -> Optional[StatusHistoryDB]:
        """
        Get the latest status history entry for a single property.

        Args:
            property_id: Property ID

        Returns:
            Latest StatusHistoryDB if present, otherwise None
        """
        results = self.get_latest_for_properties([property_id])
        return results.get(property_id)

    def get_latest_for_properties(self, property_ids: List[int]) -> Dict[int, StatusHistoryDB]:
        """
        Get the latest status history entry for multiple properties efficiently.

        Uses a subquery to find the max(update_date) per property and joins
        back to the status_history table to retrieve the full row.

        Args:
            property_ids: list of property IDs

        Returns:
            Dict mapping property_id -> latest StatusHistoryDB
        """
        if not property_ids:
            return {}

        try:
            # Subquery: property_id, max(update_date) grouped by property_id
            subq = (
                select(
                    StatusHistoryDB.property_id,
                    func.max(StatusHistoryDB.update_date).label("max_date"),
                )
                .where(StatusHistoryDB.property_id.in_(property_ids))
                .group_by(StatusHistoryDB.property_id)
                .subquery()
            )

            # Join status_history with subquery on property_id and update_date == max_date
            statement = (
                select(StatusHistoryDB)
                .join(
                    subq,
                    (StatusHistoryDB.property_id == subq.c.property_id)
                    & (StatusHistoryDB.update_date == subq.c.max_date),
                )
            )

            rows = self.session.exec(statement).all()

            return {row.property_id: row for row in rows}
        except Exception:
            return {}

    def get_latest_by_status_id(self, status_id: int) -> Dict[int, StatusHistoryDB]:
        """
        Get the latest status history entry for all properties with a specific status_id.

        Used for filtering properties by their current status.

        Args:
            status_id: Status ID to filter by

        Returns:
            Dict mapping property_id -> latest StatusHistoryDB for properties with that status
        """
        try:
            # Subquery: for each property, get the max(update_date) without any filter
            subq = (
                select(
                    StatusHistoryDB.property_id,
                    func.max(StatusHistoryDB.update_date).label("max_date"),
                )
                .group_by(StatusHistoryDB.property_id)
                .subquery()
            )

            # Join to find latest status_history records with the requested status_id
            statement = (
                select(StatusHistoryDB)
                .join(
                    subq,
                    (StatusHistoryDB.property_id == subq.c.property_id)
                    & (StatusHistoryDB.update_date == subq.c.max_date),
                )
                .where(StatusHistoryDB.status_id == status_id)
            )

            rows = self.session.exec(statement).all()

            return {row.property_id: row for row in rows}
        except Exception:
            return {}
