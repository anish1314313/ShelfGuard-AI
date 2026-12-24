from decimal import Decimal

import pytest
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


@pytest.mark.parametrize(
    ("query", "expected_name", "near_match"),
    [
        ("brand=Farm%20Fresh", "Whole Milk", {"brand": "Farm Fresh Outlet"}),
        (
            "supplier=Local%20Dairy",
            "Whole Milk",
            {"supplier": "Local Dairy Services"},
        ),
        (
            "storage_location=Cooler%20A",
            "Whole Milk",
            {"storage_location": "Cooler A-Overflow"},
        ),
    ],
)
def test_inventory_list_exact_filters(
    api_client,
    query,
    expected_name,
    near_match,
) -> None:
    api_client("POST", "/inventory", json=inventory_payload())
    api_client(
        "POST",
        "/inventory",
        json=inventory_payload(
            product_name="Oat Milk",
            brand="Other Brand",
            supplier="Other Supplier",
            storage_location="Shelf B",
        ),
    )
    api_client(
        "POST",
        "/inventory",
        json=inventory_payload(product_name="Near Match", **near_match),
    )

    response = api_client("GET", f"/inventory?{query}")

    assert response.status_code == 200
    assert [item["product_name"] for item in response.json()] == [expected_name]


def test_inventory_list_search_is_case_insensitive_and_combines_filters(
    api_client,
) -> None:
    expected = api_client(
        "POST",
        "/inventory",
        json=inventory_payload(product_name="Whole Milk"),
    ).json()
    api_client(
        "POST",
        "/inventory",
        json=inventory_payload(
            product_name="Almond Milk",
            supplier="Different Supplier",
        ),
    )
    api_client(
        "POST",
        "/inventory",
        json=inventory_payload(product_name="Whole Bread"),
    )

    response = api_client(
        "GET",
        "/inventory?search=mIlK&supplier=Local%20Dairy&brand=Farm%20Fresh",
    )

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [expected["id"]]


def test_inventory_list_search_casefolds_unicode_product_names(api_client) -> None:
    eclair = api_client(
        "POST",
        "/inventory",
        json=inventory_payload(product_name="Éclair"),
    ).json()
    strasse = api_client(
        "POST",
        "/inventory",
        json=inventory_payload(product_name="Straße"),
    ).json()
    api_client(
        "POST",
        "/inventory",
        json=inventory_payload(product_name="Milk"),
    )

    accented_response = api_client(
        "GET",
        "/inventory",
        params={"search": "écl"},
    )
    casefold_response = api_client(
        "GET",
        "/inventory",
        params={"search": "STRASSE"},
    )

    assert [item["id"] for item in accented_response.json()] == [eclair["id"]]
    assert [item["id"] for item in casefold_response.json()] == [strasse["id"]]


def test_inventory_list_expiration_bounds_are_inclusive_and_exclude_nulls(
    api_client,
) -> None:
    lower_bound = api_client(
        "POST",
        "/inventory",
        json=inventory_payload(
            product_name="Lower",
            expiration_date="2026-12-01",
        ),
    ).json()
    middle = api_client(
        "POST",
        "/inventory",
        json=inventory_payload(
            product_name="Middle",
            expiration_date="2026-12-15",
        ),
    ).json()
    upper_bound = api_client(
        "POST",
        "/inventory",
        json=inventory_payload(
            product_name="Upper",
            expiration_date="2026-12-31",
        ),
    ).json()
    outside = api_client(
        "POST",
        "/inventory",
        json=inventory_payload(
            product_name="Outside",
            expiration_date="2027-01-01",
        ),
    )
    api_client(
        "POST",
        "/inventory",
        json=inventory_payload(product_name="No Expiration", expiration_date=None),
    )

    both_bounds = api_client(
        "GET",
        "/inventory?expires_after=2026-12-01&expires_before=2026-12-31",
    )
    after_bound = api_client(
        "GET",
        "/inventory?expires_after=2026-12-15",
    )
    before_bound = api_client(
        "GET",
        "/inventory?expires_before=2026-12-15",
    )

    assert both_bounds.status_code == 200
    assert {item["id"] for item in both_bounds.json()} == {
        lower_bound["id"],
        middle["id"],
        upper_bound["id"],
    }
    assert {item["id"] for item in after_bound.json()} == {
        middle["id"],
        upper_bound["id"],
        outside.json()["id"],
    }
    assert {item["id"] for item in before_bound.json()} == {
        lower_bound["id"],
        middle["id"],
    }


def test_inventory_list_empty_result_and_soft_deleted_exclusion(api_client) -> None:
    deleted = api_client(
        "POST",
        "/inventory",
        json=inventory_payload(product_name="Deleted Milk"),
    ).json()
    active = api_client(
        "POST",
        "/inventory",
        json=inventory_payload(product_name="Active Milk"),
    ).json()
    assert api_client("DELETE", f"/inventory/{deleted['id']}").status_code == 204

    response = api_client("GET", "/inventory?search=milk")
    empty_response = api_client("GET", "/inventory?search=not-found")

    assert [item["id"] for item in response.json()] == [active["id"]]
    assert empty_response.status_code == 200
    assert empty_response.json() == []


@pytest.mark.parametrize(
    "query",
    [
        "limit=0",
        "limit=101",
        "offset=-1",
        "offset=10001",
        "sort_by=unsupported",
        "sort_order=sideways",
        "expires_after=not-a-date",
        "expires_after=2026-12-02&expires_before=2026-12-01",
    ],
)
def test_inventory_list_rejects_invalid_query_parameters(api_client, query) -> None:
    response = api_client("GET", f"/inventory?{query}")

    assert response.status_code == 422


def test_inventory_list_sorting_has_deterministic_id_ties_and_nulls_last(
    api_client,
) -> None:
    first_apple = api_client(
        "POST",
        "/inventory",
        json=inventory_payload(
            product_name="Apple",
            quantity="5",
            received_date="2026-12-02",
        ),
    ).json()
    banana = api_client(
        "POST",
        "/inventory",
        json=inventory_payload(
            product_name="Banana",
            quantity="1",
            received_date="2026-12-01",
            expiration_date=None,
        ),
    ).json()
    second_apple = api_client(
        "POST",
        "/inventory",
        json=inventory_payload(
            product_name="Apple",
            quantity="5",
            received_date="2026-12-03",
        ),
    ).json()

    ascending = api_client(
        "GET",
        "/inventory?sort_by=product_name&sort_order=asc",
    ).json()
    descending = api_client(
        "GET",
        "/inventory?sort_by=quantity&sort_order=desc",
    ).json()
    expiration_order = api_client(
        "GET",
        "/inventory?sort_by=expiration_date&sort_order=asc",
    ).json()
    received_order = api_client(
        "GET",
        "/inventory?sort_by=received_date&sort_order=asc",
    ).json()
    id_descending = api_client(
        "GET",
        "/inventory?sort_by=id&sort_order=desc",
    ).json()

    assert [item["id"] for item in ascending] == [
        first_apple["id"],
        second_apple["id"],
        banana["id"],
    ]
    assert [item["id"] for item in descending] == [
        first_apple["id"],
        second_apple["id"],
        banana["id"],
    ]
    assert [item["id"] for item in expiration_order] == [
        first_apple["id"],
        second_apple["id"],
        banana["id"],
    ]
    assert [item["id"] for item in received_order] == [
        banana["id"],
        first_apple["id"],
        second_apple["id"],
    ]
    assert [item["id"] for item in id_descending] == [
        second_apple["id"],
        banana["id"],
        first_apple["id"],
    ]


def test_inventory_list_paginates_in_default_id_order(api_client) -> None:
    created = [
        api_client(
            "POST",
            "/inventory",
            json=inventory_payload(product_name=f"Product {index}"),
        ).json()
        for index in range(5)
    ]

    response = api_client("GET", "/inventory?limit=2&offset=2")

    assert [item["id"] for item in response.json()] == [
        created[2]["id"],
        created[3]["id"],
    ]


def test_inventory_list_accepts_maximum_offset(api_client) -> None:
    response = api_client("GET", "/inventory?offset=10000")

    assert response.status_code == 200
    assert response.json() == []


def test_inventory_list_filters_before_paginating(api_client) -> None:
    for index in range(2):
        api_client(
            "POST",
            "/inventory",
            json=inventory_payload(
                product_name=f"Unmatched {index}",
                brand="Other Brand",
            ),
        )

    matching_ids = [
        api_client(
            "POST",
            "/inventory",
            json=inventory_payload(
                product_name=f"Matched {index}",
                brand="Target Brand",
            ),
        ).json()["id"]
        for index in range(3)
    ]

    first_page = api_client(
        "GET",
        "/inventory?brand=Target%20Brand&limit=2&offset=0",
    )
    second_page = api_client(
        "GET",
        "/inventory?brand=Target%20Brand&limit=2&offset=1",
    )

    assert [item["id"] for item in first_page.json()] == matching_ids[:2]
    assert [item["id"] for item in second_page.json()] == matching_ids[1:]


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
