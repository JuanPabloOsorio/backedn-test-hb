"""Database connection manager using SQLModel for MySQL."""

import os
from typing import Optional

from sqlmodel import create_engine, Session, SQLModel

from app.business.exception_mapper import ExceptionMapper
from app.business.exceptions import DatabaseConnectionError


def get_database_url() -> str:
    """
    Get database connection URL from environment variables.

    Loads DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME from .env file.

    Returns:
        SQLAlchemy database URL string for MySQL

    Raises:
        DatabaseConnectionError: If required environment variables are missing
    """
    host = os.getenv("DB_HOST")
    port = os.getenv("DB_PORT", "3309")
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")
    database = os.getenv("DB_NAME")

    # Validate required environment variables
    missing_vars = []
    if not host:
        missing_vars.append("DB_HOST")
    if not user:
        missing_vars.append("DB_USER")
    if not password:
        missing_vars.append("DB_PASSWORD")
    if not database:
        missing_vars.append("DB_NAME")

    if missing_vars:
        app_error = DatabaseConnectionError(
            reason=f"Missing required environment variables: {', '.join(missing_vars)}"
        )
        ExceptionMapper.map_exception(app_error)
        raise app_error

    # Build MySQL connection URL: mysql+pymysql://user:password@host:port/database
    database_url = f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}"
    return database_url


def get_engine():
    """
    Create and return SQLAlchemy engine for database connection.

    Creates database tables if they don't exist.

    Returns:
        SQLAlchemy Engine instance

    Raises:
        DatabaseConnectionError: If connection fails
    """
    try:
        database_url = get_database_url()
        engine = create_engine(database_url, echo=False)

        # Create all tables defined in SQLModel
        SQLModel.metadata.create_all(engine)

        return engine
    except Exception as e:
        app_error = ExceptionMapper.map_exception(e)
        raise app_error


def get_session() -> Session:
    """
    Get a new active database session.

    Creates a fresh Session connected to the database via SQLModel.

    Returns:
        SQLModel Session instance

    Usage:
        session = get_session()
        try:
            # Use session for database operations
            result = session.exec(select(PropertyDB)).all()
        finally:
            session.close()

    Raises:
        DatabaseConnectionError: If connection fails
    """
    try:
        engine = get_engine()
        session = Session(engine)
        return session
    except Exception as e:
        app_error = ExceptionMapper.map_exception(e)
        raise app_error

