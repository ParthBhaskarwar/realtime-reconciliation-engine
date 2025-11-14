"""
Script to seed example data for demo purposes.
"""
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from app.core.db import SessionLocal, engine, Base
from app.models.transaction import Transaction, SystemName, TransactionStatus

# Create tables
Base.metadata.create_all(bind=engine)

db = SessionLocal()

try:
    # Clear existing data
    db.query(Transaction).delete()
    db.commit()

    base_time = datetime.utcnow() - timedelta(days=1)
    
    transactions = []
    
    # Perfect matches (5 transactions)
    for i in range(1, 6):
        txn_id = f"TXN{i:03d}"
        amount = 1000.0 + (i * 100)
        timestamp = base_time + timedelta(hours=i)
        
        transactions.extend([
            Transaction(
                external_id=txn_id,
                system_name=SystemName.CORE,
                amount=amount,
                timestamp=timestamp,
                status=TransactionStatus.SUCCESS
            ),
            Transaction(
                external_id=txn_id,
                system_name=SystemName.GATEWAY,
                amount=amount,
                timestamp=timestamp,
                status=TransactionStatus.SUCCESS
            ),
        ])
    
    # Missing in GATEWAY (2 transactions)
    for i in range(6, 8):
        txn_id = f"TXN{i:03d}"
        amount = 1000.0 + (i * 100)
        timestamp = base_time + timedelta(hours=i)
        
        transactions.append(
            Transaction(
                external_id=txn_id,
                system_name=SystemName.CORE,
                amount=amount,
                timestamp=timestamp,
                status=TransactionStatus.SUCCESS
            )
        )
    
    # Missing in CORE (2 transactions)
    for i in range(8, 10):
        txn_id = f"TXN{i:03d}"
        amount = 1000.0 + (i * 100)
        timestamp = base_time + timedelta(hours=i)
        
        transactions.append(
            Transaction(
                external_id=txn_id,
                system_name=SystemName.GATEWAY,
                amount=amount,
                timestamp=timestamp,
                status=TransactionStatus.SUCCESS
            )
        )
    
    # Amount mismatches (2 transactions)
    for i in range(10, 12):
        txn_id = f"TXN{i:03d}"
        amount = 1000.0 + (i * 100)
        timestamp = base_time + timedelta(hours=i)
        
        transactions.extend([
            Transaction(
                external_id=txn_id,
                system_name=SystemName.CORE,
                amount=amount,
                timestamp=timestamp,
                status=TransactionStatus.SUCCESS
            ),
            Transaction(
                external_id=txn_id,
                system_name=SystemName.GATEWAY,
                amount=amount + 50.0,  # Different amount
                timestamp=timestamp,
                status=TransactionStatus.SUCCESS
            ),
        ])
    
    # Timestamp mismatches (2 transactions - > 5 seconds difference)
    for i in range(12, 14):
        txn_id = f"TXN{i:03d}"
        amount = 1000.0 + (i * 100)
        timestamp = base_time + timedelta(hours=i)
        
        transactions.extend([
            Transaction(
                external_id=txn_id,
                system_name=SystemName.CORE,
                amount=amount,
                timestamp=timestamp,
                status=TransactionStatus.SUCCESS
            ),
            Transaction(
                external_id=txn_id,
                system_name=SystemName.GATEWAY,
                amount=amount,
                timestamp=timestamp + timedelta(seconds=10),  # 10 seconds difference
                status=TransactionStatus.SUCCESS
            ),
        ])
    
    # Status mismatches (2 transactions)
    for i in range(14, 16):
        txn_id = f"TXN{i:03d}"
        amount = 1000.0 + (i * 100)
        timestamp = base_time + timedelta(hours=i)
        
        transactions.extend([
            Transaction(
                external_id=txn_id,
                system_name=SystemName.CORE,
                amount=amount,
                timestamp=timestamp,
                status=TransactionStatus.SUCCESS
            ),
            Transaction(
                external_id=txn_id,
                system_name=SystemName.GATEWAY,
                amount=amount,
                timestamp=timestamp,
                status=TransactionStatus.FAILED  # Different status
            ),
        ])
    
    db.add_all(transactions)
    db.commit()
    
    print(f"✅ Successfully seeded {len(transactions)} transactions")
    print(f"   - CORE: {len([t for t in transactions if t.system_name == SystemName.CORE])}")
    print(f"   - GATEWAY: {len([t for t in transactions if t.system_name == SystemName.GATEWAY])}")
    
except Exception as e:
    print(f"❌ Error seeding data: {e}")
    db.rollback()
finally:
    db.close()

