"""
Reconciliation Pydantic schemas.
"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, List

from app.models.transaction import SystemName
from app.models.mismatch import MismatchType


class ReconciliationRequest(BaseModel):
    """Schema for reconciliation request."""
    system_a: SystemName
    system_b: SystemName
    timestamp_tolerance_seconds: int = 2


class MismatchResponse(BaseModel):
    """Schema for mismatch response."""
    id: int
    reconciliation_run_id: int
    txn_external_id: str
    system_a_present: bool
    system_b_present: bool
    amount_a: Optional[float]
    amount_b: Optional[float]
    timestamp_a: Optional[datetime]
    timestamp_b: Optional[datetime]
    status_a: Optional[str]
    status_b: Optional[str]
    type: MismatchType
    details: Optional[str]

    class Config:
        from_attributes = True


class ReconciliationRunResponse(BaseModel):
    """Schema for reconciliation run response."""
    id: int
    started_at: datetime
    finished_at: Optional[datetime]
    system_a: str
    system_b: str
    total_a: int
    total_b: int
    matched_count: int
    mismatched_count: int

    class Config:
        from_attributes = True


class ReconciliationResponse(BaseModel):
    """Schema for reconciliation response."""
    run_id: int
    total_a: int
    total_b: int
    matched_count: int
    mismatched_count: int
    mismatch_type_counts: Dict[str, int]

