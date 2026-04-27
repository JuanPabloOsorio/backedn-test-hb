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
        - If status filter is provided, validate and fetch properties with that specific status.
        - If no status filter is provided, default to properties with any of: pre_venta, en_venta, vendido.
        - Fetch base properties using year_built and city filters.
        - Filter by latest status from status_history table.

        Args:
            filters: Optional PropertyFilters for year_built, city, status

        Returns:
            List of Property domain model instances matching filters
        """
        try:
            # Step 1: Create filters for base property fetch (without status)
            base_filters = None
            if filters:
                base_filters = PropertyFilters(
                    year_built=filters.year_built,
                    city=filters.city,
                    status=None  # Status is handled separately
                )

            # Fetch base properties using repository-level filters
            properties_db = self.property_repository.get_all(base_filters)

            if not properties_db:
                # No base results - return semantic empty response
                raise NoResultsError(filters_applied={
                    "year_built": filters.year_built if filters else None,
                    "city": filters.city if filters else None,
                    "status": filters.status if filters else None,
                })

            # If status repositories are not provided, keep backwards compatible behavior
            if self.status_repository is None or self.status_history_repository is None:
                return [self._map_to_domain(prop, None) for prop in properties_db]

            # Step 2: Handle status filtering
            requested_status_name = filters.status if filters else None
            
            if requested_status_name:
                # User provided a specific status - validate and fetch only that status
                valid_statuses = {s.value for s in PropertyStatus}
                if requested_status_name not in valid_statuses:
                    raise NoResultsError(filters_applied={
                        "year_built": filters.year_built if filters else None,
                        "city": filters.city if filters else None,
                        "status": filters.status if filters else None,
                    })
                
                # Get the status record by name
                status_records = self.status_repository.get_by_names([requested_status_name])
                if not status_records:
                    raise NoResultsError(filters_applied={
                        "year_built": filters.year_built if filters else None,
                        "city": filters.city if filters else None,
                        "status": filters.status if filters else None,
                    })
                
                target_status = status_records[0]
                
                # Get latest status history for properties with this specific status_id
                histories_by_property = self.status_history_repository.get_latest_by_status_id(target_status.id)
                
                # Filter base properties to only those with the requested status
                allowed_property_ids = set(histories_by_property.keys())
                filtered_properties = [p for p in properties_db if p.id in allowed_property_ids]
                
                status_by_id = {target_status.id: target_status}
            else:
                # No status filter - default to all visible statuses
                default_status_names = [s.value for s in PropertyStatus]
                statuses = self.status_repository.get_by_names(default_status_names)
                
                if not statuses:
                    raise NoResultsError(filters_applied={
                        "year_built": filters.year_built if filters else None,
                        "city": filters.city if filters else None,
                        "status": None,
                    })
                
                allowed_status_ids = {s.id for s in statuses}
                status_by_id = {s.id: s for s in statuses}
                
                # Get latest status history for all base properties
                property_ids = [p.id for p in properties_db]
                histories_by_property = self.status_history_repository.get_latest_for_properties(property_ids)
                
                # Filter properties whose latest status is in allowed_status_ids
                filtered_properties = []
                for prop in properties_db:
                    hist = histories_by_property.get(prop.id)
                    if hist is None:
                        continue
                    if hist.status_id in allowed_status_ids:
                        filtered_properties.append(prop)

            if not filtered_properties:
                # No properties after status filtering
                raise NoResultsError(filters_applied={
                    "year_built": filters.year_built if filters else None,
                    "city": filters.city if filters else None,
                    "status": filters.status if filters else None,
                })

            # Step 3: Map to domain models, resolving status names from status history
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
