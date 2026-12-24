"""Single-user room snapshots. Audio stays in the browser."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Mapped, Session, mapped_column

from backend.app.database import Base, get_db


class Layout(Base):
    __tablename__ = "roomsense_layouts"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    x_cm: Mapped[int]
    y_cm: Mapped[int]
    rug: Mapped[bool]
    curtains: Mapped[bool]
    baseline_s: Mapped[float]


class LayoutInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, strict=True)
    name: str = Field(min_length=1, max_length=60)
    x_cm: int = Field(ge=75, le=405, multiple_of=5)
    y_cm: int = Field(ge=65, le=345, multiple_of=5)
    rug: bool
    curtains: bool
    baseline_s: float = Field(ge=0.15, le=2.5, multiple_of=0.01)


class Snapshot(LayoutInput):
    model_config = ConfigDict(from_attributes=True)
    id: int


router = APIRouter(prefix="/api/roomsense/layouts", tags=["RoomSense"])


@router.post("", response_model=Snapshot, status_code=201)
def save_layout(data: LayoutInput, db: Session = Depends(get_db)):
    layout = Layout(**data.model_dump())
    db.add(layout)
    db.commit()
    db.refresh(layout)
    return layout


@router.get("", response_model=list[Snapshot])
def list_layouts(db: Session = Depends(get_db)):
    return db.scalars(select(Layout).order_by(Layout.id.desc())).all()


@router.delete("/{layout_id}", status_code=204)
def remove_layout(layout_id: int, db: Session = Depends(get_db)):
    layout = db.get(Layout, layout_id)
    if layout is None:
        raise HTTPException(404, "Layout not found")
    db.delete(layout)
    db.commit()
