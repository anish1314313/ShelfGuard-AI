import pytest

URL = "/api/roomsense/layouts"
SAMPLE = dict(name=" Dorm ", x_cm=120, y_cm=105, rug=True, curtains=False, baseline_s=0.65)


def test_snapshot_roundtrip(api_client):
    assert api_client("GET", URL).json() == []
    result = api_client("POST", URL, json=SAMPLE)
    assert result.status_code == 201
    data = result.json()
    assert data == dict(SAMPLE, name="Dorm", id=data["id"])
    assert api_client("GET", URL).json() == [data]
    path = f"{URL}/{data['id']}"
    assert api_client("DELETE", path).status_code == 204
    assert api_client("GET", URL).json() == []
    assert api_client("DELETE", path).status_code == 404


@pytest.mark.parametrize("change", [
    {"x_cm": 0}, {"y_cm": 66}, {"name": " "}, {"rug": "false"},
    {"baseline_s": 2.51}, {"audio": "should stay local"}
])
def test_reject_invalid_snapshots(api_client, change):
    assert api_client("POST", URL, json=SAMPLE | change).status_code == 422
    assert api_client("GET", URL).json() == []


def test_studio(api_client):
    assert "RoomSense" in api_client("GET", "/").text
    assert api_client("GET", "/.env").status_code == 404
