"""
Mismatch model.
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, Boolean, Enum
import enum

from app.core.db import Base


class MismatchType(str, enum.Enum):
    """Mismatch type enum."""
    MISSING_IN_A = "MISSING_IN_A"
    MISSING_IN_B = "MISSING_IN_B"
    AMOUNT_MISMATCH = "AMOUNT_MISMATCH"
    TIMESTAMP_MISMATCH = "TIMESTAMP_MISMATCH"
    STATUS_MISMATCH = "STATUS_MISMATCH"


class Mismatch(Base):
    """Mismatch table model."""
    __tablename__ = "mismatches"

    id = Column(Integer, primary_key=True, index=True)
    reconciliation_run_id = Column(Integer, ForeignKey("reconciliation_runs.id"), nullable=False, index=True)
    txn_external_id = Column(String, nullable=False, index=True)
    system_a_present = Column(Boolean, default=False)
    system_b_present = Column(Boolean, default=False)
    amount_a = Column(Float, nullable=True)
    amount_b = Column(Float, nullable=True)
    timestamp_a = Column(DateTime, nullable=True)
    timestamp_b = Column(DateTime, nullable=True)
    status_a = Column(String, nullable=True)
    status_b = Column(String, nullable=True)
    type = Column(Enum(MismatchType), nullable=False)
    details = Column(Text, nullable=True)

