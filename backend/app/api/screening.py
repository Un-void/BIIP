"""Screening router — run evidence fusion and get recommendation."""
from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.core.database import get_session
from app.core.security import decode_token
from app.models.officer import Officer
from app.models.document import Document
from app.models.evidence_atom import EvidenceAtom
from app.models.screening_result import ScreeningResult
from app.models.audit_log import AuditLog
from app.schemas.evidence import EvidenceFusionResult, EvidenceAtomRead
from app.services.identity_graph.graph_builder import IdentityGraphBuilder
from app.services.identity_graph.consistency_checker import ConsistencyChecker
from app.services.evidence.atom_factory import EvidenceAtomFactory
from app.services.evidence.fusion_engine import EvidenceFusionEngine
from app.services.freshness.freshness_service import FreshnessService

router = APIRouter()

graph_builder = IdentityGraphBuilder()
consistency_checker = ConsistencyChecker()
atom_factory = EvidenceAtomFactory()
fusion_engine = EvidenceFusionEngine()
freshness_service = FreshnessService()


async def _get_officer(authorization: str, db: AsyncSession) -> Officer:
    token = (authorization or "").replace("Bearer ", "")
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Unauthorized")
    result = await db.execute(select(Officer).where(Officer.badge_number == payload.get("sub")))
    officer = result.scalar_one_or_none()
    if not officer:
        raise HTTPException(status_code=401, detail="Officer not found")
    return officer


@router.post("/{session_id}/run", response_model=EvidenceFusionResult)
async def run_screening(
    session_id: int,
    authorization: str = Header(None),
    db: AsyncSession = Depends(get_session),
):
    """Run the full evidence fusion pipeline for a session."""
    officer = await _get_officer(authorization, db)

    docs_result = await db.execute(select(Document).where(Document.session_id == session_id))
    documents = docs_result.scalars().all()

    if not documents:
        raise HTTPException(status_code=400, detail="No documents found for session. Upload and process documents first.")

    # 1. Build identity graph
    graph = graph_builder.build(documents)

    # 2. Consistency check
    consistency_findings = consistency_checker.check(documents, graph)

    # 3. Freshness check
    freshness_findings = freshness_service.evaluate(documents)

    # 4. Generate evidence atoms
    atoms_data = atom_factory.generate_all(documents, graph, consistency_findings, freshness_findings)

    # 5. Persist atoms
    atom_objs = []
    for a in atoms_data:
        atom = EvidenceAtom(session_id=session_id, **a)
        db.add(atom)
        atom_objs.append(atom)
    await db.commit()

    # 6. Fuse evidence
    fusion = fusion_engine.fuse(atoms_data)

    # 7. Persist screening result
    result = ScreeningResult(
        session_id=session_id,
        recommendation=fusion["recommendation"],
        overall_score=fusion["overall_score"],
        confidence=fusion["confidence"],
        evidence_summary=fusion["summary"],
        identity_graph=graph,
        has_tamper_flags=any(a.get("source") == "TAMPER_ANALYSIS" and a.get("verdict") == "RAISES_CONCERN" for a in atoms_data),
        has_biometric_mismatch=any(a.get("source") == "FACE_VERIFICATION" and a.get("verdict") == "RAISES_CONCERN" for a in atoms_data),
        has_watchlist_hit=any(a.get("source") == "WATCHLIST_CHECK" and a.get("verdict") == "RAISES_CONCERN" for a in atoms_data),
        has_doc_inconsistency=any(a.get("source") == "CROSS_DOC_CONSISTENCY" and a.get("verdict") == "RAISES_CONCERN" for a in atoms_data),
        freshness_degraded=any(f.get("freshness_state") in ["VERIFIED_STALE", "UNAVAILABLE"] for f in freshness_findings),
    )
    db.add(result)

    audit = AuditLog(session_id=session_id, officer_id=officer.id, event_type="SCREENING_COMPLETE",
                     event_data={"recommendation": fusion["recommendation"], "score": fusion["overall_score"]})
    db.add(audit)
    await db.commit()

    from datetime import datetime, timezone
    return EvidenceFusionResult(
        session_id=session_id,
        recommendation=fusion["recommendation"],
        overall_score=fusion["overall_score"],
        confidence=fusion["confidence"],
        atoms=[EvidenceAtomRead(
            id=i, session_id=session_id, created_at=datetime.now(timezone.utc), **a
        ) for i, a in enumerate(atoms_data)],
        identity_graph=graph,
        flags={
            "tamper": result.has_tamper_flags,
            "biometric_mismatch": result.has_biometric_mismatch,
            "watchlist_hit": result.has_watchlist_hit,
            "doc_inconsistency": result.has_doc_inconsistency,
            "freshness_degraded": result.freshness_degraded,
        },
        generated_at=datetime.now(timezone.utc),
    )


@router.get("/{session_id}/result", response_model=EvidenceFusionResult)
async def get_screening_result(
    session_id: int,
    authorization: str = Header(None),
    db: AsyncSession = Depends(get_session),
):
    await _get_officer(authorization, db)
    result = await db.execute(select(ScreeningResult).where(ScreeningResult.session_id == session_id))
    sr = result.scalar_one_or_none()
    if not sr:
        raise HTTPException(status_code=404, detail="No screening result found. Run /screening/{session_id}/run first.")

    # Serialize atoms to the EvidenceAtomRead schema for consistent front‑end consumption
    atoms_result = await db.execute(select(EvidenceAtom).where(EvidenceAtom.session_id == session_id))
    raw_atoms = atoms_result.scalars().all()
    atoms = [
        EvidenceAtomRead(
            id=a.id,
            session_id=a.session_id,
            created_at=a.created_at,
            **a.dict(exclude={"id", "session_id", "created_at"})
        )
        for a in raw_atoms
    ]

    return EvidenceFusionResult(
        session_id=session_id,
        recommendation=sr.recommendation,
        overall_score=sr.overall_score,
        confidence=sr.confidence,
        atoms=atoms,
        identity_graph=sr.identity_graph,
        flags={
            "tamper": sr.has_tamper_flags,
            "biometric_mismatch": sr.has_biometric_mismatch,
            "watchlist_hit": sr.has_watchlist_hit,
            "doc_inconsistency": sr.has_doc_inconsistency,
            "freshness_degraded": sr.freshness_degraded,
        },
        generated_at=sr.generated_at,
    )
