from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class PropertyLike:
    user_id: int
    property_id: int

    def __post_init__(self) -> None:
        if self.user_id <= 0:
            raise ValueError("user_id must be a positive integer")
        if self.property_id <= 0:
            raise ValueError("property_id must be a positive integer")


@dataclass
class User:
    id: int
    username: str
    email: str
    password: str
    likes: list[PropertyLike] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.id <= 0:
            raise ValueError("id must be a positive integer")
        self.username = self._validate_required_text(self.username, "username")
        self.email = self._validate_email(self.email)
        self.password = self._validate_required_text(self.password, "password")

    @staticmethod
    def _validate_required_text(value: str, field_name: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError(f"{field_name} must not be empty")
        return cleaned

    @classmethod
    def _validate_email(cls, value: str) -> str:
        cleaned = cls._validate_required_text(value, "email")
        if "@" not in cleaned:
            raise ValueError("email must be a valid email address")
        return cleaned

    def authenticate(self, password_attempt: str) -> bool:
        return self.password == password_attempt

    def like_property(self, property_id: int) -> None:
        if property_id <= 0:
            raise ValueError("property_id must be a positive integer")
        if self.has_liked(property_id):
            return
        self.likes.append(PropertyLike(user_id=self.id, property_id=property_id))

    def unlike_property(self, property_id: int) -> None:
        self.likes = [like for like in self.likes if like.property_id != property_id]

    def has_liked(self, property_id: int) -> bool:
        return any(like.property_id == property_id for like in self.likes)

    @property
    def liked_property_ids(self) -> list[int]:
        return [like.property_id for like in self.likes]
