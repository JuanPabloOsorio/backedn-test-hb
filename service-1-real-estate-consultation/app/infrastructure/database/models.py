from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlmodel import SQLModel, Field


class AuthUserDB(SQLModel, table=True):
    __tablename__ = "auth_user" # type: ignore
    
    id: int = Field(default=None, primary_key=True)
    password: str
    username: str
    email: str


class PropertyDB(SQLModel, table=True):
    __tablename__ = "property" # type: ignore
    
    id: int = Field(default=None, primary_key=True)
    address: str
    city: str
    price: int
    description: str
    year: int


class StatusDB(SQLModel, table=True):
    __tablename__ = "status" # type: ignore
    
    id: int = Field(default=None, primary_key=True)
    name: str
    label: str


class StatusHistoryDB(SQLModel, table=True):
    __tablename__ = "status_history" # type: ignore
    
    id: int = Field(default=None, primary_key=True)
    property_id: int = Field(foreign_key="property.id")
    status_id: int = Field(foreign_key="status.id")
    update_date: datetime

