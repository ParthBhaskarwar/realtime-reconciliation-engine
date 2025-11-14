"""
Transaction Pydantic schemas.
"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional

from app.models.transaction import SystemName, TransactionStatus


class TransactionCreate(BaseModel):
    """Schema for creating a transaction."""
    external_id: str
    system_name: SystemName
    amount: float
    currency: str = "INR"
    timestamp: datetime
    status: TransactionStatus
    raw_payload: Optional[str] = None


class TransactionResponse(BaseModel):
    """Schema for transaction response."""
    id: int
    external_id: str
    system_name: SystemName
    amount: float
    currency: str
    timestamp: datetime
    status: TransactionStatus
    raw_payload: Optional[str]
    ingested_at: datetime

    class Config:
        from_attributes = True

