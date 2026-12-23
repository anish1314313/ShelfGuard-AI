import asyncio

from httpx import ASGITransport, AsyncClient

from backend.app.main import app


def test_health_endpoint_reports_api_liveness() -> None:
    async def get_health_response():
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as client:
            return await client.get("/health")

    response = asyncio.run(get_health_response())

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
