"""Database operations for inventory batches."""

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.inventory import InventoryBatch
from backend.app.schemas.inventory import InventoryCreate, InventoryUpdate


def create_inventory_batch(
    db: Session,
    inventory: InventoryCreate,
) -> InventoryBatch:
    batch = InventoryBatch(**inventory.model_dump())
    db.add(batch)
    db.commit()
    db.refresh(batch)
    return batch


def list_inventory_batches(db: Session) -> list[InventoryBatch]:
    statement = (
        select(InventoryBatch)
        .where(InventoryBatch.deleted_at.is_(None))
        .order_by(InventoryBatch.id)
    )
    return list(db.scalars(statement).all())


def get_inventory_batch(db: Session, inventory_id: int) -> InventoryBatch | None:
    statement = select(InventoryBatch).where(
        InventoryBatch.id == inventory_id,
        InventoryBatch.deleted_at.is_(None),
    )
    return db.scalar(statement)


def update_inventory_batch(
    db: Session,
    inventory_id: int,
    inventory: InventoryUpdate,
) -> InventoryBatch | None:
    batch = get_inventory_batch(db, inventory_id)
    if batch is None:
        return None

    for field_name, value in inventory.model_dump(exclude_unset=True).items():
        setattr(batch, field_name, value)

    db.commit()
    db.refresh(batch)
    return batch


def soft_delete_inventory_batch(db: Session, inventory_id: int) -> bool:
    batch = get_inventory_batch(db, inventory_id)
    if batch is None:
        return False

    batch.deleted_at = datetime.now(timezone.utc)
    db.commit()
    return True
