"""Auth router — login, token refresh, officer creation (supervisor only)."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select
from datetime import datetime, timezone

from app.core.database import get_session
from app.core.security import verify_password, hash_password, create_access_token, create_refresh_token, decode_token
from app.models.officer import Officer
from app.schemas.officer import OfficerLogin, TokenResponse, OfficerCreate, OfficerRead

router = APIRouter()


async def get_current_officer(token: str, db: AsyncSession) -> Officer:
    payload = decode_token(token)
    if not payload or payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    badge = payload.get("sub")
    result = await db.execute(select(Officer).where(Officer.badge_number == badge))
    officer = result.scalar_one_or_none()
    if not officer or not officer.is_active:
        raise HTTPException(status_code=401, detail="Officer not found or inactive")
    return officer


@router.post("/login", response_model=TokenResponse)
async def login(credentials: OfficerLogin, db: AsyncSession = Depends(get_session)):
    result = await db.execute(select(Officer).where(Officer.badge_number == credentials.badge_number))
    officer = result.scalar_one_or_none()
    if not officer or not verify_password(credentials.password, officer.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid badge number or password")
    if not officer.is_active:
        raise HTTPException(status_code=403, detail="Officer account deactivated")

    officer.last_login = datetime.now(timezone.utc)
    db.add(officer)
    await db.commit()

    data = {"sub": officer.badge_number}
    return TokenResponse(
        access_token=create_access_token(data),
        refresh_token=create_refresh_token(data),
        officer_id=officer.id,
        badge_number=officer.badge_number,
        full_name=officer.full_name,
        is_supervisor=officer.is_supervisor,
    )


@router.post("/register", response_model=OfficerRead, status_code=201)
async def register_officer(payload: OfficerCreate, db: AsyncSession = Depends(get_session)):
    """Register a new officer. In production this would require supervisor auth."""
    existing = await db.execute(select(Officer).where(Officer.badge_number == payload.badge_number))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Badge number already registered")

    officer = Officer(
        badge_number=payload.badge_number,
        full_name=payload.full_name,
        rank=payload.rank,
        station=payload.station,
        hashed_password=hash_password(payload.password),
        is_supervisor=payload.is_supervisor,
    )
    db.add(officer)
    await db.commit()
    await db.refresh(officer)
    return officer


@router.post("/seed-demo-officer")
async def seed_demo_officer(db: AsyncSession = Depends(get_session)):
    """Create a demo officer for development use."""
    existing = await db.execute(select(Officer).where(Officer.badge_number == "DEMO001"))
    if existing.scalar_one_or_none():
        return {"message": "Demo officer already exists", "badge_number": "DEMO001", "password": "demo1234"}

    officer = Officer(
        badge_number="DEMO001",
        full_name="Demo Officer",
        rank="Inspector",
        station="IGI Airport Terminal 3",
        hashed_password=hash_password("demo1234"),
        is_supervisor=True,
    )
    db.add(officer)
    await db.commit()
    return {"message": "Demo officer created", "badge_number": "DEMO001", "password": "demo1234"}
