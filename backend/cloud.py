from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from backend.main import app as api

app = FastAPI(
    title="Loan Intelligence",
    docs_url=None,
    redoc_url=None,
    openapi_url=None
)

app.mount("/api", api)

frontend_path = (
    Path(__file__).resolve().parents[1]
    / "frontend_dist"
)

app.mount(
    "/",
    StaticFiles(directory=frontend_path, html=True),
    name="frontend"
)