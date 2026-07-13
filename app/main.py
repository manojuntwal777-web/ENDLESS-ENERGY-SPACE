from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes.analysis_jobs import router as analysis_jobs_router
from app.core.config import get_settings
from app.db.base import Base
from app.db.session import engine

# Import models so their tables are registered on Base.metadata before create_all runs.
from app.models.analysis_job import AnalysisJob  # noqa: F401

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Backend API for detecting and characterizing exoplanets from noisy Kepler/K2 light curves.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    # Dev convenience: auto-create tables if they don't exist yet (no Alembic migration set up yet).
    Base.metadata.create_all(bind=engine)


@app.get("/health", tags=["system"])
def health_check() -> dict[str, str]:
    return {"status": "ok", "environment": settings.environment}


app.include_router(analysis_jobs_router, prefix=settings.api_v1_prefix)
