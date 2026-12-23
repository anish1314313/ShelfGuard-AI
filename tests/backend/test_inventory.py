from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from backend.app.models.inventory import InventoryBatch


def inventory_payload(**overrides: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "product_name": "Whole Milk",
        "brand": "Farm Fresh",
        "barcode": "0123456789012",
        "lot_number": "LOT-2026-001",
        "supplier": "Local Dairy",
        "storage_location": "Cooler A",
        "quantity": "12.500",
        "received_date": "2026-12-01",
        "expiration_date": "2026-12-15",
    }
    return payload | overrides


def test_inventory_create_list_and_get(api_client) -> None:
    create_response = api_client(
        "POST",
        "/inventory",
        json=inventory_payload(),
    )

    assert create_response.status_code == 201
    created = create_response.json()
    assert created["id"] > 0
    assert created["product_name"] == "Whole Milk"
    assert Decimal(str(created["quantity"])) == Decimal("12.500")

    list_response = api_client("GET", "/inventory")
    assert list_response.status_code == 200
    assert [item["id"] for item in list_response.json()] == [created["id"]]

    get_response = api_client("GET", f"/inventory/{created['id']}")
    assert get_response.status_code == 200
    assert get_response.json()["lot_number"] == "LOT-2026-001"


def test_inventory_create_and_patch_validation(api_client) -> None:
    missing_required = inventory_payload()
    missing_required.pop("supplier")
    missing_response = api_client(
        "POST",
        "/inventory",
        json=missing_required,
    )
    assert missing_response.status_code == 422

    negative_quantity = api_client(
        "POST",
        "/inventory",
        json=inventory_payload(quantity="-0.001"),
    )
    assert negative_quantity.status_code == 422

    created = api_client(
        "POST",
        "/inventory",
        json=inventory_payload(),
    ).json()
    negative_patch = api_client(
        "PATCH",
        f"/inventory/{created['id']}",
        json={"quantity": -1},
    )
    assert negative_patch.status_code == 422


def test_inventory_patch_updates_fields_and_allows_clearing_optionals(
    api_client,
) -> None:
    created = api_client(
        "POST",
        "/inventory",
        json=inventory_payload(),
    ).json()

    response = api_client(
        "PATCH",
        f"/inventory/{created['id']}",
        json={
            "quantity": "8.250",
            "storage_location": "Cooler B",
            "barcode": None,
            "expiration_date": None,
        },
    )

    assert response.status_code == 200
    updated = response.json()
    assert Decimal(str(updated["quantity"])) == Decimal("8.250")
    assert updated["storage_location"] == "Cooler B"
    assert updated["barcode"] is None
    assert updated["expiration_date"] is None


def test_inventory_missing_records_return_404(api_client) -> None:
    assert api_client("GET", "/inventory/9999").status_code == 404
    assert (
        api_client(
            "PATCH",
            "/inventory/9999",
            json={"storage_location": "Cooler B"},
        ).status_code
        == 404
    )
    assert api_client("DELETE", "/inventory/9999").status_code == 404


def test_inventory_delete_soft_deletes_and_hides_record(
    api_client,
    isolated_session_factory: sessionmaker[Session],
) -> None:
    created = api_client(
        "POST",
        "/inventory",
        json=inventory_payload(),
    ).json()

    response = api_client("DELETE", f"/inventory/{created['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert api_client("GET", f"/inventory/{created['id']}").status_code == 404
    assert api_client("GET", "/inventory").json() == []

    with isolated_session_factory() as session:
        stored_batch = session.scalar(
            select(InventoryBatch).where(InventoryBatch.id == created["id"])
        )

    assert stored_batch is not None
    assert stored_batch.deleted_at is not None


def test_inventory_endpoints_are_in_swagger_openapi(api_client) -> None:
    docs_response = api_client("GET", "/docs")
    openapi_response = api_client("GET", "/openapi.json")

    assert docs_response.status_code == 200
    assert openapi_response.status_code == 200
    paths = openapi_response.json()["paths"]
    assert set(paths["/inventory"]) == {"get", "post"}
    assert set(paths["/inventory/{inventory_id}"]) == {
        "delete",
        "get",
        "patch",
    }
