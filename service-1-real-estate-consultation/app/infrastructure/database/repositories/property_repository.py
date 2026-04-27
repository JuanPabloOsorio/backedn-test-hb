"""Property repository implementation using SQLModel ORM."""

from typing import Optional

from sqlmodel import Session, select

from app.business.repositories import IPropertyRepository
from app.domain.property import PropertyFilters
from app.infrastructure.database.models import PropertyDB


class PropertyRepository(IPropertyRepository):
    """SQLModel-based implementation of property repository."""

    def __init__(self, session: Session):
        """
        Initialize property repository.

        Args:
            session: SQLModel session instance for database operations
        """
        self.session = session

    def get_by_id(self, property_id: int) -> Optional[PropertyDB]:
        """
        Get property by ID.

        Args:
            property_id: Property ID

        Returns:
            PropertyDB if found, None otherwise
        """
        try:
            statement = select(PropertyDB).where(PropertyDB.id == property_id)
            return self.session.exec(statement).first()
        except Exception:
            return None

    def get_all(self, filters: Optional[PropertyFilters] = None) -> list[PropertyDB]:
        """
        Get all properties, optionally filtered.

        Always filters for valid properties (non-null/non-zero values):
        - city is not null
        - address is not null
        - price is not 0
        - year is not 0

        Optionally filters by year_built and/or city.

        Args:
            filters: Optional PropertyFilters for year_built and city

        Returns:
            List of PropertyDB instances matching the constant and provided filters
        """
        try:
            statement = select(PropertyDB)

            # Constant filters: only return valid properties
            statement = statement.where(PropertyDB.city.isnot(None))
            statement = statement.where(PropertyDB.address.isnot(None))
            statement = statement.where(PropertyDB.price != 0)
            statement = statement.where(PropertyDB.year != 0)

            if filters:
                if filters.year_built is not None:
                    statement = statement.where(PropertyDB.year == filters.year_built)

                if filters.city is not None:
                    statement = statement.where(
                        PropertyDB.city.ilike(filters.city)
                    )

            return self.session.exec(statement).all()
        except Exception:
            return []

    def create(self, property: PropertyDB) -> PropertyDB:
        """
        Create a new property.

        Args:
            property: PropertyDB instance to create

        Returns:
            Created PropertyDB with ID
        """
        try:
            self.session.add(property)
            self.session.commit()
            self.session.refresh(property)
            return property
        except Exception:
            self.session.rollback()
            raise

    def update(
        self, property_id: int, property: PropertyDB
    ) -> Optional[PropertyDB]:
        """
        Update an existing property.

        Args:
            property_id: Property ID to update
            property: Updated PropertyDB instance

        Returns:
            Updated PropertyDB if found, None otherwise
        """
        try:
            existing = self.get_by_id(property_id)
            if not existing:
                return None

            property.id = property_id
            self.session.merge(property)
            self.session.commit()
            return self.get_by_id(property_id)
        except Exception:
            self.session.rollback()
            raise

    def delete(self, property_id: int) -> bool:
        """
        Delete a property by ID.

        Args:
            property_id: Property ID to delete

        Returns:
            True if deleted, False if not found
        """
        try:
            property = self.get_by_id(property_id)
            if not property:
                return False

            self.session.delete(property)
            self.session.commit()
            return True
        except Exception:
            self.session.rollback()
            return False

