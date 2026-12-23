from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import URL, create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from backend.app import database


@pytest.fixture
def isolated_session_factory(tmp_path: Path) -> Iterator[sessionmaker[Session]]:
    engine = create_engine(
        URL.create("sqlite", database=str(tmp_path / "test.db")),
        connect_args={"check_same_thread": False},
    )
    yield sessionmaker(bind=engine, autoflush=False, autocommit=False)
    engine.dispose()


def test_database_dependency_connects_to_isolated_sqlite(
    monkeypatch: pytest.MonkeyPatch,
    isolated_session_factory: sessionmaker[Session],
) -> None:
    monkeypatch.setattr(database, "SessionLocal", isolated_session_factory)
    session_generator = database.get_db()
    session = next(session_generator)

    try:
        assert session.scalar(text("SELECT 1")) == 1
    finally:
        session_generator.close()
