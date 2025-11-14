"""
Statistics service for dashboard data.
"""
from datetime import datetime, timedelta
from typing import Dict, List
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.transaction import Transaction
from app.models.reconciliation_run import ReconciliationRun
from app.models.mismatch import Mismatch
from app.schemas.stats import SystemStats, MismatchTimeSeries


class StatsService:
    """Service for generating statistics and dashboard data."""

    @staticmethod
    def get_summary_stats(db: Session) -> Dict:
        """
        Get summary statistics for the dashboard.

        Returns:
            Dictionary with summary stats
        """
        # Total transactions per system
        system_counts = (
            db.query(
                Transaction.system_name,
                func.count(Transaction.id).label('count')
            )
            .group_by(Transaction.system_name)
            .all()
        )

        total_transactions_per_system = [
            SystemStats(system_name=system.value, total_transactions=count)
            for system, count in system_counts
        ]

        # Total reconciliations
        total_reconciliations = db.query(ReconciliationRun).count()

        # Latest run
        latest_run = db.query(ReconciliationRun).order_by(ReconciliationRun.started_at.desc()).first()
        latest_run_dict = None
        if latest_run:
            latest_run_dict = {
                "id": latest_run.id,
                "started_at": latest_run.started_at.isoformat(),
                "finished_at": latest_run.finished_at.isoformat() if latest_run.finished_at else None,
                "system_a": latest_run.system_a,
                "system_b": latest_run.system_b,
                "total_a": latest_run.total_a,
                "total_b": latest_run.total_b,
                "matched_count": latest_run.matched_count,
                "mismatched_count": latest_run.mismatched_count,
            }

        # Mismatches by type
        mismatch_counts = (
            db.query(
                Mismatch.type,
                func.count(Mismatch.id).label('count')
            )
            .group_by(Mismatch.type)
            .all()
        )

        mismatches_by_type = {
            mismatch_type.value: count
            for mismatch_type, count in mismatch_counts
        }

        # Mismatches over time (last 7 days, grouped by day)
        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        
        # Group by day and type
        daily_mismatches = (
            db.query(
                func.date(ReconciliationRun.started_at).label('date'),
                Mismatch.type,
                func.count(Mismatch.id).label('count')
            )
            .join(ReconciliationRun, Mismatch.reconciliation_run_id == ReconciliationRun.id)
            .filter(ReconciliationRun.started_at >= seven_days_ago)
            .group_by('date', Mismatch.type)
            .order_by('date')
            .all()
        )

        time_series = [
            MismatchTimeSeries(
                time_bucket=str(date),
                count=count,
                type=mismatch_type.value
            )
            for date, mismatch_type, count in daily_mismatches
        ]

        return {
            "total_transactions_per_system": total_transactions_per_system,
            "total_reconciliations": total_reconciliations,
            "latest_run": latest_run_dict,
            "mismatches_by_type": mismatches_by_type,
            "mismatches_over_time": time_series,
        }

