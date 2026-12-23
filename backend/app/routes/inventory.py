"""HTTP routes for inventory batch management."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.inventory import InventoryBatch
from backend.app.schemas.inventory import InventoryCreate, InventoryRead, InventoryUpdate
from backend.app.services import inventory as inventory_service

router = APIRouter(prefix="/inventory", tags=["inventory"])
DatabaseSession = Annotated[Session, Depends(get_db)]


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


@router.get("", response_model=list[InventoryRead])
def list_inventory(db: DatabaseSession) -> list[InventoryBatch]:
    return inventory_service.list_inventory_batches(db)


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
