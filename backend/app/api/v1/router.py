"""Top-level API v1 router."""

from fastapi import APIRouter

from app.api.v1 import admin_publication, auth, health, public

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(public.router)
api_router.include_router(admin_publication.router)
