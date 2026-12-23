"""FastAPI application entry point."""

from fastapi import FastAPI

from backend.app.config import get_settings

app = FastAPI(title=get_settings().app_name)


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    """Report that the API process is responsive."""

    return {"status": "ok"}
