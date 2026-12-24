"""Pydantic schemas for inventory batch requests and responses."""

from datetime import date
from decimal import Decimal
from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)

ProductName = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=200),
]
BrandName = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=100),
]
Barcode = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=64),
]
LotNumber = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=128),
]
SupplierName = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=200),
]
StorageLocation = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=200),
]
Quantity = Annotated[
    Decimal,
    Field(ge=0, max_digits=12, decimal_places=3),
]


class InventoryCreate(BaseModel):
    """Required and optional data for creating an inventory batch."""

    model_config = ConfigDict(extra="forbid")

    product_name: ProductName
    brand: BrandName
    barcode: Barcode | None = None
    lot_number: LotNumber
    supplier: SupplierName
    storage_location: StorageLocation
    quantity: Quantity
    received_date: date
    expiration_date: date | None = None


class InventoryUpdate(BaseModel):
    """Partial inventory batch update; omitted fields remain unchanged."""

    model_config = ConfigDict(extra="forbid")

    product_name: ProductName | None = None
    brand: BrandName | None = None
    barcode: Barcode | None = None
    lot_number: LotNumber | None = None
    supplier: SupplierName | None = None
    storage_location: StorageLocation | None = None
    quantity: Quantity | None = None
    received_date: date | None = None
    expiration_date: date | None = None

    @model_validator(mode="after")
    def validate_patch_fields(self) -> "InventoryUpdate":
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")

        non_nullable_fields = (
            "product_name",
            "brand",
            "lot_number",
            "supplier",
            "storage_location",
            "quantity",
            "received_date",
        )
        for field_name in non_nullable_fields:
            if field_name in self.model_fields_set and getattr(self, field_name) is None:
                raise ValueError(f"{field_name} cannot be null")

        return self


class InventoryRead(BaseModel):
    """Public inventory batch representation."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    product_name: str
    brand: str
    barcode: str | None
    lot_number: str
    supplier: str
    storage_location: str
    quantity: Decimal
    received_date: date
    expiration_date: date | None


class InventoryPage(BaseModel):
    """Paginated inventory list response."""

    items: list[InventoryRead]
    total: int
    limit: int
    offset: int
    has_more: bool
