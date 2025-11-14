"""
Reconciliation service - core business logic.
"""
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.models.transaction import Transaction, SystemName
from app.models.reconciliation_run import ReconciliationRun
from app.models.mismatch import Mismatch, MismatchType


class ReconciliationService:
    """Service for reconciling transactions between systems."""

    @staticmethod
    def reconcile(
        db: Session,
        system_a: SystemName,
        system_b: SystemName,
        timestamp_tolerance_seconds: int = 2,
        time_range_start: Optional[datetime] = None,
        time_range_end: Optional[datetime] = None
    ) -> Tuple[ReconciliationRun, List[Mismatch], Dict[str, int]]:
        """
        Reconcile transactions between two systems.

        Returns:
            Tuple of (ReconciliationRun, List[Mismatch], mismatch_type_counts)
        """
        # Create reconciliation run
        run = ReconciliationRun(
            system_a=system_a.value,
            system_b=system_b.value,
            started_at=datetime.utcnow()
        )
        db.add(run)
        db.flush()  # Get the run ID

        # Fetch transactions for both systems
        query_a = db.query(Transaction).filter(Transaction.system_name == system_a)
        query_b = db.query(Transaction).filter(Transaction.system_name == system_b)

        if time_range_start:
            query_a = query_a.filter(Transaction.timestamp >= time_range_start)
            query_b = query_b.filter(Transaction.timestamp >= time_range_start)

        if time_range_end:
            query_a = query_a.filter(Transaction.timestamp <= time_range_end)
            query_b = query_b.filter(Transaction.timestamp <= time_range_end)

        transactions_a = {txn.external_id: txn for txn in query_a.all()}
        transactions_b = {txn.external_id: txn for txn in query_b.all()}

        run.total_a = len(transactions_a)
        run.total_b = len(transactions_b)

        # Find all unique external IDs
        all_external_ids = set(transactions_a.keys()) | set(transactions_b.keys())

        mismatches = []
        matched_count = 0
        mismatch_type_counts = {
            MismatchType.MISSING_IN_A.value: 0,
            MismatchType.MISSING_IN_B.value: 0,
            MismatchType.AMOUNT_MISMATCH.value: 0,
            MismatchType.TIMESTAMP_MISMATCH.value: 0,
            MismatchType.STATUS_MISMATCH.value: 0,
        }

        for external_id in all_external_ids:
            txn_a = transactions_a.get(external_id)
            txn_b = transactions_b.get(external_id)

            # Check for missing transactions
            if txn_a is None:
                mismatch = Mismatch(
                    reconciliation_run_id=run.id,
                    txn_external_id=external_id,
                    system_a_present=False,
                    system_b_present=True,
                    amount_b=txn_b.amount,
                    timestamp_b=txn_b.timestamp,
                    status_b=txn_b.status.value,
                    type=MismatchType.MISSING_IN_A,
                    details=f"Transaction {external_id} missing in {system_a.value}"
                )
                mismatches.append(mismatch)
                mismatch_type_counts[MismatchType.MISSING_IN_A.value] += 1
                continue

            if txn_b is None:
                mismatch = Mismatch(
                    reconciliation_run_id=run.id,
                    txn_external_id=external_id,
                    system_a_present=True,
                    system_b_present=False,
                    amount_a=txn_a.amount,
                    timestamp_a=txn_a.timestamp,
                    status_a=txn_a.status.value,
                    type=MismatchType.MISSING_IN_B,
                    details=f"Transaction {external_id} missing in {system_b.value}"
                )
                mismatches.append(mismatch)
                mismatch_type_counts[MismatchType.MISSING_IN_B.value] += 1
                continue

            # Both present - check for mismatches
            mismatch_types = []
            details_parts = []

            # Amount mismatch
            if abs(txn_a.amount - txn_b.amount) > 0.01:  # Allow small floating point differences
                mismatch_types.append(MismatchType.AMOUNT_MISMATCH)
                details_parts.append(f"Amount mismatch: {txn_a.amount} vs {txn_b.amount}")

            # Timestamp mismatch
            time_diff = abs((txn_a.timestamp - txn_b.timestamp).total_seconds())
            if time_diff > timestamp_tolerance_seconds:
                mismatch_types.append(MismatchType.TIMESTAMP_MISMATCH)
                details_parts.append(f"Timestamp mismatch: {time_diff:.2f}s difference")

            # Status mismatch
            if txn_a.status != txn_b.status:
                mismatch_types.append(MismatchType.STATUS_MISMATCH)
                details_parts.append(f"Status mismatch: {txn_a.status.value} vs {txn_b.status.value}")

            if mismatch_types:
                # Create a mismatch record for the primary type (first one found)
                primary_type = mismatch_types[0]
                mismatch = Mismatch(
                    reconciliation_run_id=run.id,
                    txn_external_id=external_id,
                    system_a_present=True,
                    system_b_present=True,
                    amount_a=txn_a.amount,
                    amount_b=txn_b.amount,
                    timestamp_a=txn_a.timestamp,
                    timestamp_b=txn_b.timestamp,
                    status_a=txn_a.status.value,
                    status_b=txn_b.status.value,
                    type=primary_type,
                    details="; ".join(details_parts)
                )
                mismatches.append(mismatch)
                mismatch_type_counts[primary_type.value] += 1

                # Count additional mismatch types
                for mismatch_type in mismatch_types[1:]:
                    mismatch_type_counts[mismatch_type.value] += 1
            else:
                matched_count += 1

        # Save all mismatches
        db.add_all(mismatches)

        # Update run summary
        run.matched_count = matched_count
        run.mismatched_count = len(mismatches)
        run.finished_at = datetime.utcnow()

        db.commit()
        db.refresh(run)

        return run, mismatches, mismatch_type_counts

