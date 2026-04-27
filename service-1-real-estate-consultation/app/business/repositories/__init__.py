"""Business layer repository interfaces."""

from app.business.repositories.i_property_repository import IPropertyRepository
from app.business.repositories.i_status_repository import IStatusRepository
from app.business.repositories.i_status_history_repository import IStatusHistoryRepository

__all__ = [
    "IPropertyRepository",
    "IStatusRepository",
    "IStatusHistoryRepository",
]
