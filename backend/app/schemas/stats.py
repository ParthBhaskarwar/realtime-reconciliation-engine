"""
Stats Pydantic schemas.
"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Dict, List


class SystemStats(BaseModel):
    """System statistics."""
    system_name: str
    total_transactions: int


class MismatchTimeSeries(BaseModel):
    """Mismatch time series data point."""
    time_bucket: str
    count: int
    type: str


class StatsSummary(BaseModel):
    """Summary statistics response."""
    total_transactions_per_system: List[SystemStats]
    total_reconciliations: int
    latest_run: Optional[Dict]
    mismatches_by_type: Dict[str, int]
    mismatches_over_time: List[MismatchTimeSeries]

