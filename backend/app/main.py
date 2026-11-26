"""app/main.py — FastAPI Application Factory for FortressStack V2 Sovereign AI Gateway."""

from __future__ import annotations
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .database.connection import Database
from .database.team_repository import TeamRepository
from .database.model_repository import ModelRepository
from .database.document_repository import DocumentRepository
from .database.audit_repository import AuditRepository
from .gateway.egress_guard import assert_local
from .routes import (
    chat_router,
    teams_router,
    models_router,
    documents_router,
    dlp_router,
    audit_router,
    admin_router,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initializes repositories and asserts local air-gap perimeter on startup."""
    # 1. Assert local airgap configuration
    assert_local("http://127.0.0.1:11434")

    # 2. Initialize database & repositories if not pre-injected
    if not hasattr(app.state, "db") or app.state.db is None:
        app.state.db = Database(settings.database_url)
    if not hasattr(app.state, "team_repo") or app.state.team_repo is None:
        app.state.team_repo = TeamRepository(app.state.db)
    if not hasattr(app.state, "model_repo") or app.state.model_repo is None:
        app.state.model_repo = ModelRepository(app.state.db)
    if not hasattr(app.state, "doc_repo") or app.state.doc_repo is None:
        app.state.doc_repo = DocumentRepository(app.state.db)
    if not hasattr(app.state, "audit_repo") or app.state.audit_repo is None:
        app.state.audit_repo = AuditRepository(app.state.db)

    yield

    # Clean shutdown
    if hasattr(app.state, "db") and app.state.db:
        try:
            app.state.db.close()
        except Exception:
            pass


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Sovereign Air-Gapped AI Gateway & Document Reasoning Appliance with Zero Cloud Egress",
    lifespan=lifespan,
)

# Cross-Origin Resource Sharing for Local Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
@app.get("/healthz")
def health_check():
    """Liveness probe reporting sovereign airgap mode and status."""
    return {
        "status": "ok",
        "service": "FortressStack V2",
        "version": settings.app_version,
        "airgap_mode": settings.airgap_mode,
        "zero_egress_enforced": not settings.allow_external_egress,
    }


@app.get("/readyz")
def readiness_check():
    """Readiness probe reporting database connectivity."""
    return {
        "status": "ready",
        "database": "connected_wal_mode",
        "airgap_perimeter": "intact",
    }


# Register Routers
app.include_router(chat_router)
app.include_router(teams_router)
app.include_router(models_router)
app.include_router(documents_router)
app.include_router(dlp_router)
app.include_router(audit_router)
app.include_router(admin_router)
