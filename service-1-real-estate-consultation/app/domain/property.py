from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
from typing import Any


class PropertyStatus(str, Enum):
    PRE_VENTA = "pre_venta"
    EN_VENTA = "en_venta"
    VENDIDO = "vendido"


@dataclass(frozen=True)
class PropertyFilters:
    year_built: int | None = None
    city: str | None = None
    condition: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "city", self._normalize_optional_text(self.city))
        object.__setattr__(
            self, "condition", self._normalize_optional_text(self.condition)
        )

    @staticmethod
    def _normalize_optional_text(value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned or None


@dataclass
class Property:
    id: int
    address: str
    city: str
    status: PropertyStatus
    sale_price: Decimal
    description: str
    year_built: int | None = None
    condition: str | None = None

    def __post_init__(self) -> None:
        self.address = self._validate_required_text(self.address, "address")
        self.city = self._validate_required_text(self.city, "city")
        self.description = self.description.strip() if self.description else ""
        self.sale_price = self._validate_sale_price(self.sale_price)
        self.year_built = self._validate_year_built(self.year_built)

    @staticmethod
    def _validate_required_text(value: str, field_name: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError(f"{field_name} must not be empty")
        return cleaned

    @staticmethod
    def _validate_sale_price(value: Decimal) -> Decimal:
        if value <= 0:
            raise ValueError("sale_price must be greater than zero")
        return value

    @staticmethod
    def _validate_year_built(value: int | None) -> int | None:
        if value is None:
            return None
        if value <= 0:
            raise ValueError("year_built must be a positive integer")
        return value

    def matches_filters(self, filters: PropertyFilters) -> bool:
        if filters.year_built is not None and self.year_built != filters.year_built:
            return False
        if filters.city is not None and self.city.casefold() != filters.city.casefold():
            return False
        if filters.condition is not None:
            if self.condition is None:
                return False
            if self.condition.casefold() != filters.condition.casefold():
                return False
        return True

    def to_visible_payload(self) -> dict[str, Any]:
        return {
            "address": self.address,
            "city": self.city,
            "status": self.status.value,
            "sale_price": str(self.sale_price),
            "description": self.description,
        }

