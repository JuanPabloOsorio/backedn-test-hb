"""Status repository implementation using SQLModel ORM."""

from typing import Optional, List

from sqlmodel import Session, select

from app.business.repositories import IStatusRepository
from app.infrastructure.database.models import StatusDB


class StatusRepository(IStatusRepository):
    """SQLModel-based implementation of status repository."""

    def __init__(self, session: Session):
        """
        Initialize status repository.

        Args:
            session: SQLModel session instance for database operations
        """
        self.session = session

    def get_by_id(self, status_id: int) -> Optional[StatusDB]:
        """
        Get status by ID.

        Args:
            status_id: Status ID

        Returns:
            StatusDB if found, None otherwise
        """
        try:
            statement = select(StatusDB).where(StatusDB.id == status_id)
            return self.session.exec(statement).first()
        except Exception:
            return None

    def get_all(self) -> List[StatusDB]:
        """
        Get all statuses.

        Returns:
            List of StatusDB instances
        """
        try:
            statement = select(StatusDB)
            return self.session.exec(statement).all()
        except Exception:
            return []

    # Backwards-compatible alias used by some parts of the codebase
    def list_all(self) -> List[StatusDB]:
        """
        Alias for get_all to match repository expectations.

        Returns:
            List of StatusDB instances
        """
        return self.get_all()

    def get_by_name(self, name: str) -> Optional[StatusDB]:
        """
        Get a status by its unique name.

        Args:
            name: status name

        Returns:
            StatusDB if found, None otherwise
        """
        try:
            statement = select(StatusDB).where(StatusDB.name == name)
            return self.session.exec(statement).first()
        except Exception:
            return None

    def get_by_names(self, names: List[str]) -> List[StatusDB]:
        """
        Get statuses by a list of names.

        Args:
            names: list of status names

        Returns:
            List of StatusDB instances matching the names
        """
        if not names:
            return []
        try:
            statement = select(StatusDB).where(StatusDB.name.in_(names))
            return self.session.exec(statement).all()
        except Exception:
            return []

    def create(self, status: StatusDB) -> StatusDB:
        """
        Create a new status.

        Args:
            status: StatusDB instance to create

        Returns:
            Created StatusDB with ID
        """
        try:
            self.session.add(status)
            self.session.commit()
            self.session.refresh(status)
            return status
        except Exception:
            self.session.rollback()
            raise
