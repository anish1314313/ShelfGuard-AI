"""Database operations for inventory batches."""

from datetime import date, datetime, timezone
from typing import Literal

from sqlalchemy import func, select
from sqlalchemy.orm import Session
from sqlalchemy.sql.elements import ColumnElement

from backend.app.models.inventory import InventoryBatch
from backend.app.schemas.inventory import InventoryCreate, InventoryUpdate

InventorySortField = Literal[
    "id",
    "product_name",
    "expiration_date",
    "received_date",
    "quantity",
]
SortOrder = Literal["asc", "desc"]


def _case_insensitive_exact_filter(
    db: Session,
    column: ColumnElement[str],
    value: str,
) -> ColumnElement[bool]:
    if db.get_bind().dialect.name == "sqlite":
        return func.shelfguard_casefold(column) == func.shelfguard_casefold(value)
    return func.lower(column) == value.lower()


def create_inventory_batch(
    db: Session,
    inventory: InventoryCreate,
) -> InventoryBatch:
    batch = InventoryBatch(**inventory.model_dump())
    db.add(batch)
    db.commit()
    db.refresh(batch)
    return batch


def list_inventory_batches(
    db: Session,
    *,
    search: str | None,
    brand: str | None,
    supplier: str | None,
    storage_location: str | None,
    expires_before: date | None,
    expires_after: date | None,
    sort_by: InventorySortField,
    sort_order: SortOrder,
    limit: int,
    offset: int,
) -> tuple[list[InventoryBatch], int]:
    filters: list[ColumnElement[bool]] = [InventoryBatch.deleted_at.is_(None)]

    if search is not None:
        if db.get_bind().dialect.name == "sqlite":
            filters.append(
                func.instr(
                    func.shelfguard_casefold(InventoryBatch.product_name),
                    func.shelfguard_casefold(search),
                )
                > 0
            )
        else:
            filters.append(
                InventoryBatch.product_name.ilike(f"%{search}%")
            )
    if brand is not None:
        filters.append(
            _case_insensitive_exact_filter(db, InventoryBatch.brand, brand)
        )
    if supplier is not None:
        filters.append(
            _case_insensitive_exact_filter(db, InventoryBatch.supplier, supplier)
        )
    if storage_location is not None:
        filters.append(
            _case_insensitive_exact_filter(
                db,
                InventoryBatch.storage_location,
                storage_location,
            )
        )
    if expires_before is not None or expires_after is not None:
        filters.append(InventoryBatch.expiration_date.is_not(None))
    if expires_before is not None:
        filters.append(
            InventoryBatch.expiration_date <= expires_before
        )
    if expires_after is not None:
        filters.append(
            InventoryBatch.expiration_date >= expires_after
        )

    total = db.scalar(
        select(func.count(InventoryBatch.id)).where(*filters)
    )
    if total is None:
        raise RuntimeError("Inventory total query returned no result")

    statement = select(InventoryBatch).where(*filters)
    sort_column = {
        "id": InventoryBatch.id,
        "product_name": InventoryBatch.product_name,
        "expiration_date": InventoryBatch.expiration_date,
        "received_date": InventoryBatch.received_date,
        "quantity": InventoryBatch.quantity,
    }[sort_by]
    primary_order = (
        sort_column.asc().nulls_last()
        if sort_order == "asc"
        else sort_column.desc().nulls_last()
    )
    ordering = [primary_order]
    if sort_by != "id":
        ordering.append(InventoryBatch.id.asc())

    statement = statement.order_by(*ordering).limit(limit).offset(offset)
    return list(db.scalars(statement).all()), total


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
