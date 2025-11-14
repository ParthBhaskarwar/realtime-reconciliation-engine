"""
ReconciliationRun model.
"""
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func

from app.core.db import Base


class ReconciliationRun(Base):
    """Reconciliation run table model."""
    __tablename__ = "reconciliation_runs"

    id = Column(Integer, primary_key=True, index=True)
    started_at = Column(DateTime, server_default=func.now(), nullable=False)
    finished_at = Column(DateTime, nullable=True)
    system_a = Column(String, nullable=False)
    system_b = Column(String, nullable=False)
    total_a = Column(Integer, default=0)
    total_b = Column(Integer, default=0)
    matched_count = Column(Integer, default=0)
    mismatched_count = Column(Integer, default=0)

