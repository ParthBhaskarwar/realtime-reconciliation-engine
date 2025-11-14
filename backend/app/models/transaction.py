"""
Transaction model.
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Enum
from sqlalchemy.sql import func
import enum

from app.core.db import Base


class SystemName(str, enum.Enum):
    """System name enum."""
    CORE = "CORE"
    GATEWAY = "GATEWAY"


class TransactionStatus(str, enum.Enum):
    """Transaction status enum."""
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    PENDING = "PENDING"


class Transaction(Base):
    """Transaction table model."""
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String, nullable=False, index=True)
    system_name = Column(Enum(SystemName), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    currency = Column(String, default="INR")
    timestamp = Column(DateTime, nullable=False, index=True)
    status = Column(Enum(TransactionStatus), nullable=False)
    raw_payload = Column(Text, nullable=True)
    ingested_at = Column(DateTime, server_default=func.now(), nullable=False)

