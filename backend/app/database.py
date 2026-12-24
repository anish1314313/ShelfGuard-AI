"""SQLAlchemy engine, session factory, and declarative base."""

import sqlite3
from collections.abc import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from backend.app.config import get_settings


def _unicode_casefold(value: str | None) -> str | None:
    return value.casefold() if value is not None else None


def register_sqlite_functions(
    dbapi_connection: sqlite3.Connection,
    _: object,
) -> None:
    dbapi_connection.create_function(
        "shelfguard_casefold",
        1,
        _unicode_casefold,
        deterministic=True,
    )


settings = get_settings()
database_url = settings.database_url
connect_args = (
    {"check_same_thread": False}
    if make_url(database_url).get_backend_name() == "sqlite"
    else {}
)

engine = create_engine(database_url, connect_args=connect_args)
if make_url(database_url).get_backend_name() == "sqlite":
    event.listen(engine, "connect", register_sqlite_functions)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    """Base class for future SQLAlchemy models."""


def get_db() -> Generator[Session, None, None]:
    """Yield a database session and close it after the request."""

    with SessionLocal() as session:
        yield session
