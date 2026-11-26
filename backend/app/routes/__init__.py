"""app/routes/__init__.py — API route exports."""
from .v1_chat import router as chat_router
from .teams import router as teams_router
from .models import router as models_router
from .documents import router as documents_router
from .dlp import router as dlp_router
from .audit import router as audit_router
from .admin import router as admin_router

__all__ = [
    "chat_router",
    "teams_router",
    "models_router",
    "documents_router",
    "dlp_router",
    "audit_router",
    "admin_router",
]
