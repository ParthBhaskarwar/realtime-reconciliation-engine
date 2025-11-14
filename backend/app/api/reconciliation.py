"""
Reconciliation API endpoints.
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.schemas.reconciliation import (
    ReconciliationRequest,
    ReconciliationResponse,
    MismatchResponse,
    ReconciliationRunResponse
)
from app.services.reconciliation_service import ReconciliationService
from app.models.mismatch import MismatchType
from app.models.reconciliation_run import ReconciliationRun
from app.websocket.manager import manager

router = APIRouter()


@router.post("/reconcile", response_model=ReconciliationResponse)
async def run_reconciliation(
    request: ReconciliationRequest,
    db: Session = Depends(get_db)
):
    """Run reconciliation between two systems."""
    try:
        run, mismatches, mismatch_type_counts = ReconciliationService.reconcile(
            db=db,
            system_a=request.system_a,
            system_b=request.system_b,
            timestamp_tolerance_seconds=request.timestamp_tolerance_seconds
        )

        response = ReconciliationResponse(
            run_id=run.id,
            total_a=run.total_a,
            total_b=run.total_b,
            matched_count=run.matched_count,
            mismatched_count=run.mismatched_count,
            mismatch_type_counts=mismatch_type_counts
        )

        # Broadcast to WebSocket clients
        await manager.broadcast({
            "type": "reconciliation_complete",
            "data": {
                "run_id": run.id,
                "system_a": run.system_a,
                "system_b": run.system_b,
                "matched_count": run.matched_count,
                "mismatched_count": run.mismatched_count,
            }
        })

        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/reconcile/{run_id}/mismatches", response_model=List[MismatchResponse])
async def get_mismatches(
    run_id: int,
    type: Optional[MismatchType] = Query(None, description="Filter by mismatch type"),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get mismatches for a reconciliation run."""
    query = db.query(Mismatch).filter(Mismatch.reconciliation_run_id == run_id)

    if type:
        query = query.filter(Mismatch.type == type)

    # Pagination
    offset = (page - 1) * page_size
    mismatches = query.offset(offset).limit(page_size).all()

    return mismatches


@router.get("/reconcile/runs", response_model=List[ReconciliationRunResponse])
async def get_reconciliation_runs(
    db: Session = Depends(get_db)
):
    """Get all reconciliation runs."""
    runs = db.query(ReconciliationRun).order_by(ReconciliationRun.started_at.desc()).all()
    return runs

