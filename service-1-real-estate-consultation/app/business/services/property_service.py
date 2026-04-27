"""Property service for business logic and search operations."""

from typing import Optional, List
from decimal import Decimal

from app.business.repositories import (
    IPropertyRepository,
    IStatusRepository,
    IStatusHistoryRepository,
)
from app.business.exception_mapper import ExceptionMapper
from app.business.exceptions import NotFoundError, NoResultsError
from app.domain.property import PropertyFilters, Property, PropertyStatus
from app.infrastructure.database.models import PropertyDB, StatusDB, StatusHistoryDB


class PropertyService:
    """Service layer for property operations following Clean Architecture."""

    def __init__(
        self,
        property_repository: IPropertyRepository,
        status_repository: IStatusRepository | None = None,
        status_history_repository: IStatusHistoryRepository | None = None,
    ) -> None:
        """
        Initialize property service with repository dependencies.

        Args:
            property_repository: Repository interface for property data access
            status_repository: Repository interface for status lookups
            status_history_repository: Repository interface for status history lookups
        """
        self.property_repository = property_repository
        self.status_repository = status_repository
        self.status_history_repository = status_history_repository

    def search(self, filters: Optional[PropertyFilters] = None) -> List[Property]:
        """
        Search for properties matching optional filters.

        Behavior:
        - If filters provided, use them when fetching base properties.
        - If filters is None, apply a default status filter for ['pre_venta','en_venta','vendido'].
        - Validate status names via StatusRepository to obtain status IDs.
        - Use StatusHistoryRepository to obtain the latest status entry per property and
          filter properties by those latest statuses.

        Args:
            filters: Optional PropertyFilters for year_built, city, condition

        Returns:
            List of Property domain model instances matching filters
        """
        try:
            # Step 1: Fetch base properties using repository-level filters (excluding status)
            properties_db = self.property_repository.get_all(filters)

            if not properties_db:
                # No base results - return semantic empty response
                raise NoResultsError(filters_applied={
                    "year_built": filters.year_built if filters else None,
                    "city": filters.city if filters else None,
                    "condition": filters.condition if filters else None,
                })

            # If status repositories are not provided, keep previous behavior (backwards compatible):
            # simply map DB models to domain and return.
            if self.status_repository is None or self.status_history_repository is None:
                return [self._map_to_domain(prop, None) for prop in properties_db]

            # Step 2: Determine allowed status names (default to all visible statuses if none provided)
            default_status_names = [s.value for s in PropertyStatus]

            # Validate / fetch status records for allowed names
            statuses: List[StatusDB] = self.status_repository.get_by_names(default_status_names)
            found_names = {s.name for s in statuses}
            missing = set(default_status_names) - found_names
            if missing:
                # Domain-level inconsistency: expected statuses missing in DB
                missing_name = next(iter(missing))
                raise NotFoundError("status", missing_name)

            allowed_status_ids = {s.id for s in statuses}
            status_by_id = {s.id: s for s in statuses}

            # Step 3: Get latest status history entries for the candidate properties
            property_ids = [p.id for p in properties_db]
            histories: List[StatusHistoryDB] = self.status_history_repository.get_latest_status_for_properties(property_ids)
            histories_by_property = {h.property_id: h for h in histories}

            # Step 4: Filter properties whose latest status is in allowed_status_ids
            filtered_properties: List[PropertyDB] = []
            for prop in properties_db:
                hist = histories_by_property.get(prop.id)
                if hist is None:
                    # Missing status history is a domain inconsistency
                    raise NotFoundError("status_history", prop.id)
                if hist.status_id in allowed_status_ids:
                    filtered_properties.append(prop)

            if not filtered_properties:
                # No properties after status filtering
                raise NoResultsError(filters_applied={
                    "year_built": filters.year_built if filters else None,
                    "city": filters.city if filters else None,
                    "condition": filters.condition if filters else None,
                })

            # Step 5: Map to domain models, resolving status names from status history
            result: List[Property] = []
            for prop in filtered_properties:
                hist = histories_by_property[prop.id]
                status_db = status_by_id.get(hist.status_id)
                status_name = status_db.name if status_db else None
                result.append(self._map_to_domain(prop, status_name))

            return result
        except Exception as e:
            app_error = ExceptionMapper.map_exception(e)
            raise app_error

    @staticmethod
    def _map_to_domain(property_db: PropertyDB, status_name: str | None = None) -> Property:
        """
        Map database model to domain model.

        Args:
            property_db: PropertyDB instance from repository
            status_name: Optional status name string to map to PropertyStatus

        Returns:
            Property domain model instance
        """
        # Resolve status; default to EN_VENTA if unknown
        try:
            status_enum = PropertyStatus(status_name) if status_name else PropertyStatus.EN_VENTA
        except ValueError:
            # Unknown status name in DB - fallback and allow ExceptionMapper to handle if needed
            status_enum = PropertyStatus.EN_VENTA

        return Property(
            id=property_db.id,
            address=property_db.address,
            city=property_db.city,
            status=status_enum,
            sale_price=Decimal(str(property_db.price)),
            description=property_db.description,
            year_built=property_db.year,
        )
