"""FastAPI application entry point."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from backend.app.routes.roomsense import router as room_router

from backend.app.config import get_settings
from backend.app.database import Base, engine
from backend.app.routes.inventory import router as inventory_router


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title=get_settings().app_name, lifespan=lifespan)
app.include_router(inventory_router)


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    """Report that the API process is responsive."""

    return {"status": "ok"}


app.include_router(room_router)
app.mount(
    "/",
    StaticFiles(directory=Path(__file__).resolve().parents[2] / "frontend" / "roomsense", html=True),
    name="roomsense",
)
