from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Status:
    id: int
    name: str
    label: str

    def __post_init__(self) -> None:
        if self.id <= 0:
            raise ValueError("id must be a positive integer")
        object.__setattr__(self, "name", self._validate_required_text(self.name, "name"))
        object.__setattr__(
            self, "label", self._validate_required_text(self.label, "label")
        )

    @staticmethod
    def _validate_required_text(value: str, field_name: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError(f"{field_name} must not be empty")
        return cleaned


@dataclass(frozen=True)
class StatusHistory:
    id: int
    property_id: int
    status_id: int
    update_date: str

    def __post_init__(self) -> None:
        if self.id <= 0:
            raise ValueError("id must be a positive integer")
        if self.property_id <= 0:
            raise ValueError("property_id must be a positive integer")
        if self.status_id <= 0:
            raise ValueError("status_id must be a positive integer")
        object.__setattr__(
            self,
            "update_date",
            self._validate_required_text(self.update_date, "update_date"),
        )

    @staticmethod
    def _validate_required_text(value: str, field_name: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError(f"{field_name} must not be empty")
        return cleaned
