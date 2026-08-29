"""
BIIP — Border Identity Intelligence Platform
FastAPI Application Factory
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import structlog

from app.core.config import settings
from app.core.database import init_db
from app.api import auth, sessions, documents, biometrics, screening, audit, sync, health

logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan — startup and shutdown."""
    logger.info("BIIP starting up", env=settings.APP_ENV, mock_ai=settings.USE_MOCK_AI)
    await init_db()
    logger.info("Database initialised")
    yield
    logger.info("BIIP shutting down")


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        description=(
            "Officer-assistance platform for border checkpoints. "
            "Connects document, biometric, consistency, journey/status, "
            "and authoritative-data evidence into an explainable screening recommendation."
        ),
        version="1.0.0-sih2026",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # ── CORS ──────────────────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Routers ───────────────────────────────────────────────────
    prefix = "/api"
    app.include_router(health.router, prefix=prefix, tags=["Health"])
    app.include_router(auth.router, prefix=f"{prefix}/auth", tags=["Auth"])
    app.include_router(sessions.router, prefix=f"{prefix}/sessions", tags=["Sessions"])
    app.include_router(documents.router, prefix=f"{prefix}/documents", tags=["Documents"])
    app.include_router(biometrics.router, prefix=f"{prefix}/biometrics", tags=["Biometrics"])
    app.include_router(screening.router, prefix=f"{prefix}/screening", tags=["Screening"])
    app.include_router(audit.router, prefix=f"{prefix}/audit", tags=["Audit"])
    app.include_router(sync.router, prefix=f"{prefix}/sync", tags=["Sync"])

    return app


app = create_app()
