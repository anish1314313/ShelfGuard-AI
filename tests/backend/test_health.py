def test_health_endpoint_reports_api_liveness(api_client) -> None:
    response = api_client("GET", "/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
