from sqlalchemy import text

from backend.app import database


def test_database_dependency_connects_to_isolated_sqlite(
    isolated_session_factory,
    monkeypatch,
) -> None:
    monkeypatch.setattr(database, "SessionLocal", isolated_session_factory)
    session_generator = database.get_db()
    session = next(session_generator)

    try:
        assert session.scalar(text("SELECT 1")) == 1
    finally:
        session_generator.close()
