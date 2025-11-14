"""
Systems API endpoints for ingestion and stats.
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models.transaction import SystemName
from app.services.ingestion_service import IngestionService
from app.services.stats_service import StatsService
from app.schemas.stats import StatsSummary

router = APIRouter()


@router.post("/ingest/{system_name}")
async def ingest_csv(
    system_name: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Ingest transactions from a CSV file."""
    try:
        # Validate system name
        try:
            system_enum = SystemName[system_name.upper()]
        except KeyError:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid system name: {system_name}. Must be one of: {[s.value for s in SystemName]}"
            )

        # Read file content
        content = await file.read()

        # Parse CSV
        transactions = IngestionService.parse_csv(content, system_enum)

        if not transactions:
            raise HTTPException(status_code=400, detail="No valid transactions found in CSV")

        # Insert into database
        count = IngestionService.ingest_transactions(db, transactions)

        return {
            "message": f"Successfully ingested {count} transactions",
            "system": system_name,
            "count": count
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error ingesting file: {str(e)}")


@router.get("/stats/summary", response_model=StatsSummary)
async def get_stats_summary(db: Session = Depends(get_db)):
    """Get summary statistics for the dashboard."""
    stats = StatsService.get_summary_stats(db)
    return StatsSummary(**stats)

