"""Health check router."""
from fastapi import APIRouter
from app.core.config import settings

router = APIRouter()


@router.get("/health")
async def health_check():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": "1.0.0-sih2026",
        "env": settings.APP_ENV,
        "mock_ai": settings.USE_MOCK_AI,
    }
