"""
Ingestion service for processing CSV files.
"""
import csv
import io
from datetime import datetime
from typing import List
from sqlalchemy.orm import Session

from app.models.transaction import Transaction, SystemName, TransactionStatus
from app.schemas.transaction import TransactionCreate


class IngestionService:
    """Service for ingesting transaction data from CSV files."""

    @staticmethod
    def parse_csv(file_content: bytes, system_name: SystemName) -> List[TransactionCreate]:
        """
        Parse CSV file content into TransactionCreate objects.

        Expected CSV format:
        txn_id,amount,timestamp,status

        Example:
        TXN001,1000.50,2024-01-15T10:30:00,SUCCESS
        """
        transactions = []
        content = file_content.decode('utf-8')
        reader = csv.DictReader(io.StringIO(content))

        for row in reader:
            try:
                # Parse timestamp (support multiple formats)
                timestamp_str = row['timestamp'].strip()
                try:
                    timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
                except ValueError:
                    # Try other common formats
                    for fmt in ['%Y-%m-%d %H:%M:%S', '%Y-%m-%dT%H:%M:%S', '%Y-%m-%d %H:%M:%S.%f']:
                        try:
                            timestamp = datetime.strptime(timestamp_str, fmt)
                            break
                        except ValueError:
                            continue
                    else:
                        raise ValueError(f"Unable to parse timestamp: {timestamp_str}")

                # Parse amount
                amount = float(row['amount'].strip())

                # Parse status
                status_str = row['status'].strip().upper()
                status = TransactionStatus[status_str]

                transaction = TransactionCreate(
                    external_id=row['txn_id'].strip(),
                    system_name=system_name,
                    amount=amount,
                    timestamp=timestamp,
                    status=status,
                    raw_payload=str(row)
                )
                transactions.append(transaction)
            except (KeyError, ValueError, KeyError) as e:
                # Skip invalid rows but continue processing
                print(f"Error parsing row: {row}, error: {e}")
                continue

        return transactions

    @staticmethod
    def ingest_transactions(db: Session, transactions: List[TransactionCreate]) -> int:
        """
        Insert transactions into the database.

        Returns:
            Number of successfully inserted transactions.
        """
        db_transactions = []
        for txn_create in transactions:
            db_transaction = Transaction(
                external_id=txn_create.external_id,
                system_name=txn_create.system_name,
                amount=txn_create.amount,
                currency=txn_create.currency,
                timestamp=txn_create.timestamp,
                status=txn_create.status,
                raw_payload=txn_create.raw_payload
            )
            db_transactions.append(db_transaction)

        db.add_all(db_transactions)
        db.commit()

        return len(db_transactions)

