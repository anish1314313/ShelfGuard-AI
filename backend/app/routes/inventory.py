"""HTTP routes for inventory batch management."""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.inventory import InventoryBatch
from backend.app.schemas.inventory import (
    InventoryCreate,
    InventoryPage,
    InventoryRead,
    InventoryUpdate,
)
from backend.app.services import inventory as inventory_service
from backend.app.services.inventory import InventorySortField, SortOrder

router = APIRouter(prefix="/inventory", tags=["inventory"])
DatabaseSession = Annotated[Session, Depends(get_db)]
MAX_INVENTORY_OFFSET = 10_000


@router.post(
    "",
    response_model=InventoryRead,
    status_code=status.HTTP_201_CREATED,
)
def create_inventory(
    inventory: InventoryCreate,
    db: DatabaseSession,
) -> InventoryBatch:
    return inventory_service.create_inventory_batch(db, inventory)


@router.get("", response_model=InventoryPage)
def list_inventory(
    db: DatabaseSession,
    search: Annotated[str | None, Query(min_length=1, max_length=200)] = None,
    brand: Annotated[str | None, Query(min_length=1, max_length=100)] = None,
    supplier: Annotated[str | None, Query(min_length=1, max_length=200)] = None,
    storage_location: Annotated[
        str | None,
        Query(min_length=1, max_length=200),
    ] = None,
    expires_before: date | None = None,
    expires_after: date | None = None,
    sort_by: InventorySortField = "id",
    sort_order: SortOrder = "asc",
    limit: Annotated[int, Query(ge=1, le=100)] = 100,
    offset: Annotated[int, Query(ge=0, le=MAX_INVENTORY_OFFSET)] = 0,
) -> InventoryPage:
    if (
        expires_before is not None
        and expires_after is not None
        and expires_after > expires_before
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="expires_after must be on or before expires_before",
        )

    items, total = inventory_service.list_inventory_batches(
        db,
        search=search,
        brand=brand,
        supplier=supplier,
        storage_location=storage_location,
        expires_before=expires_before,
        expires_after=expires_after,
        sort_by=sort_by,
        sort_order=sort_order,
        limit=limit,
        offset=offset,
    )
    return InventoryPage(
        items=items,
        total=total,
        limit=limit,
        offset=offset,
        has_more=offset + len(items) < total,
    )


@router.get("/{inventory_id}", response_model=InventoryRead)
def get_inventory(inventory_id: int, db: DatabaseSession) -> InventoryBatch:
    batch = inventory_service.get_inventory_batch(db, inventory_id)
    if batch is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inventory record not found",
        )
    return batch


@router.patch("/{inventory_id}", response_model=InventoryRead)
def update_inventory(
    inventory_id: int,
    inventory: InventoryUpdate,
    db: DatabaseSession,
) -> InventoryBatch:
    batch = inventory_service.update_inventory_batch(db, inventory_id, inventory)
    if batch is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inventory record not found",
        )
    return batch


@router.delete("/{inventory_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_inventory(inventory_id: int, db: DatabaseSession) -> Response:
    if not inventory_service.soft_delete_inventory_batch(db, inventory_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inventory record not found",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
