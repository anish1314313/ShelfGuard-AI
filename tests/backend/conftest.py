"""Shared fixtures for backend tests."""

import asyncio
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest
from httpx import ASGITransport, AsyncClient, Response
from sqlalchemy import URL, create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from backend.app.database import Base, get_db, register_sqlite_functions
from backend.app.main import app


@pytest.fixture
def isolated_session_factory(
    tmp_path: Path,
) -> Iterator[sessionmaker[Session]]:
    test_engine = create_engine(
        URL.create("sqlite", database=str(tmp_path / "inventory-test.db")),
        connect_args={"check_same_thread": False},
    )
    event.listen(test_engine, "connect", register_sqlite_functions)
    Base.metadata.create_all(bind=test_engine)
    test_session_factory = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    yield test_session_factory

    test_engine.dispose()


@pytest.fixture
def api_client(
    isolated_session_factory: sessionmaker[Session],
) -> Iterator[Callable[..., Response]]:
    def override_get_db() -> Iterator[Session]:
        with isolated_session_factory() as session:
            yield session

    original_overrides = app.dependency_overrides.copy()
    app.dependency_overrides[get_db] = override_get_db

    def request(method: str, url: str, **kwargs: Any) -> Response:
        async def send_request() -> Response:
            async with AsyncClient(
                transport=ASGITransport(app=app),
                base_url="http://test",
            ) as client:
                return await client.request(method, url, **kwargs)

        return asyncio.run(send_request())

    yield request

    app.dependency_overrides.clear()
    app.dependency_overrides.update(original_overrides)
