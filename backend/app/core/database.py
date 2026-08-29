"""
BIIP — Database engine + session dependency.
"""
from sqlmodel import SQLModel, create_engine, Session
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# Synchronous engine (used by sync services and init)
sync_url = settings.DATABASE_URL.replace("sqlite+aiosqlite", "sqlite")
engine = create_engine(sync_url, connect_args={"check_same_thread": False}, echo=settings.DEBUG)

# Async engine (used by FastAPI route handlers)
async_url = settings.DATABASE_URL if "aiosqlite" in settings.DATABASE_URL else \
    settings.DATABASE_URL.replace("sqlite:///", "sqlite+aiosqlite:///")
async_engine = create_async_engine(async_url, echo=settings.DEBUG)

AsyncSessionLocal = sessionmaker(async_engine, class_=AsyncSession, expire_on_commit=False)


async def init_db():
    """Create all tables on startup."""
    # Import all models to register them with SQLModel metadata
    from app.models import officer, screening_session, document, evidence_atom, screening_result, audit_log, sync_queue  # noqa: F401
    async with async_engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


async def get_session() -> AsyncSession:
    """FastAPI dependency — yields an async DB session."""
    async with AsyncSessionLocal() as session:
        yield session
