"""backend/tests/conftest.py — Test fixtures for FortressStack V2."""

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.database.connection import Database
from app.database.team_repository import TeamRepository
from app.database.model_repository import ModelRepository
from app.database.document_repository import DocumentRepository
from app.database.audit_repository import AuditRepository


@pytest.fixture(scope="session")
def test_db():
    """In-memory SQLite database for isolated test runs."""
    db = Database("sqlite:///:memory:")
    return db


@pytest.fixture(scope="session")
def client(test_db):
    """TestClient injected with test database and repositories."""
    app.state.db = test_db
    app.state.team_repo = TeamRepository(test_db)
    app.state.model_repo = ModelRepository(test_db)
    app.state.doc_repo = DocumentRepository(test_db)
    app.state.audit_repo = AuditRepository(test_db)

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def auth_headers():
    """Standard Authorization header for default seeded defense team."""
    return {"Authorization": "Bearer fs_sec_99a8b7c6d5e4f3a2b1c0"}
