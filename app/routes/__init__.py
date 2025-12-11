"""
Routes Package
Contains API route definitions.
"""

from app.routes.organization import router as organization_router
from app.routes.admin import router as admin_router

__all__ = ["organization_router", "admin_router"]
