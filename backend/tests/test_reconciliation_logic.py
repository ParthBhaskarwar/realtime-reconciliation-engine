"""
Unit tests for reconciliation logic.
"""
import pytest
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.db import Base
from app.models.transaction import Transaction, SystemName, TransactionStatus
from app.services.reconciliation_service import ReconciliationService


@pytest.fixture
def db_session():
    """Create a test database session."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    yield session
    session.close()


@pytest.fixture
def perfect_match_dataset(db_session):
    """Create a dataset with perfectly matching transactions."""
    base_time = datetime.utcnow()
    
    transactions = [
        Transaction(
            external_id="TXN001",
            system_name=SystemName.CORE,
            amount=1000.0,
            timestamp=base_time,
            status=TransactionStatus.SUCCESS
        ),
        Transaction(
            external_id="TXN001",
            system_name=SystemName.GATEWAY,
            amount=1000.0,
            timestamp=base_time,
            status=TransactionStatus.SUCCESS
        ),
        Transaction(
            external_id="TXN002",
            system_name=SystemName.CORE,
            amount=500.0,
            timestamp=base_time + timedelta(seconds=10),
            status=TransactionStatus.SUCCESS
        ),
        Transaction(
            external_id="TXN002",
            system_name=SystemName.GATEWAY,
            amount=500.0,
            timestamp=base_time + timedelta(seconds=10),
            status=TransactionStatus.SUCCESS
        ),
    ]
    
    db_session.add_all(transactions)
    db_session.commit()
    return db_session


@pytest.fixture
def missing_in_b_dataset(db_session):
    """Create a dataset with transactions missing in system B."""
    base_time = datetime.utcnow()
    
    transactions = [
        Transaction(
            external_id="TXN001",
            system_name=SystemName.CORE,
            amount=1000.0,
            timestamp=base_time,
            status=TransactionStatus.SUCCESS
        ),
        # TXN001 missing in GATEWAY
        Transaction(
            external_id="TXN002",
            system_name=SystemName.CORE,
            amount=500.0,
            timestamp=base_time + timedelta(seconds=10),
            status=TransactionStatus.SUCCESS
        ),
        Transaction(
            external_id="TXN002",
            system_name=SystemName.GATEWAY,
            amount=500.0,
            timestamp=base_time + timedelta(seconds=10),
            status=TransactionStatus.SUCCESS
        ),
    ]
    
    db_session.add_all(transactions)
    db_session.commit()
    return db_session


@pytest.fixture
def missing_in_a_dataset(db_session):
    """Create a dataset with transactions missing in system A."""
    base_time = datetime.utcnow()
    
    transactions = [
        Transaction(
            external_id="TXN001",
            system_name=SystemName.CORE,
            amount=1000.0,
            timestamp=base_time,
            status=TransactionStatus.SUCCESS
        ),
        Transaction(
            external_id="TXN001",
            system_name=SystemName.GATEWAY,
            amount=1000.0,
            timestamp=base_time,
            status=TransactionStatus.SUCCESS
        ),
        # TXN002 missing in CORE
        Transaction(
            external_id="TXN002",
            system_name=SystemName.GATEWAY,
            amount=500.0,
            timestamp=base_time + timedelta(seconds=10),
            status=TransactionStatus.SUCCESS
        ),
    ]
    
    db_session.add_all(transactions)
    db_session.commit()
    return db_session


@pytest.fixture
def amount_mismatch_dataset(db_session):
    """Create a dataset with amount mismatches."""
    base_time = datetime.utcnow()
    
    transactions = [
        Transaction(
            external_id="TXN001",
            system_name=SystemName.CORE,
            amount=1000.0,
            timestamp=base_time,
            status=TransactionStatus.SUCCESS
        ),
        Transaction(
            external_id="TXN001",
            system_name=SystemName.GATEWAY,
            amount=1001.0,  # Different amount
            timestamp=base_time,
            status=TransactionStatus.SUCCESS
        ),
    ]
    
    db_session.add_all(transactions)
    db_session.commit()
    return db_session


@pytest.fixture
def timestamp_mismatch_dataset(db_session):
    """Create a dataset with timestamp mismatches."""
    base_time = datetime.utcnow()
    
    transactions = [
        Transaction(
            external_id="TXN001",
            system_name=SystemName.CORE,
            amount=1000.0,
            timestamp=base_time,
            status=TransactionStatus.SUCCESS
        ),
        Transaction(
            external_id="TXN001",
            system_name=SystemName.GATEWAY,
            amount=1000.0,
            timestamp=base_time + timedelta(seconds=5),  # 5 seconds difference
            status=TransactionStatus.SUCCESS
        ),
    ]
    
    db_session.add_all(transactions)
    db_session.commit()
    return db_session


@pytest.fixture
def status_mismatch_dataset(db_session):
    """Create a dataset with status mismatches."""
    base_time = datetime.utcnow()
    
    transactions = [
        Transaction(
            external_id="TXN001",
            system_name=SystemName.CORE,
            amount=1000.0,
            timestamp=base_time,
            status=TransactionStatus.SUCCESS
        ),
        Transaction(
            external_id="TXN001",
            system_name=SystemName.GATEWAY,
            amount=1000.0,
            timestamp=base_time,
            status=TransactionStatus.FAILED  # Different status
        ),
    ]
    
    db_session.add_all(transactions)
    db_session.commit()
    return db_session


def test_perfect_match(perfect_match_dataset):
    """Test reconciliation with perfectly matching transactions."""
    run, mismatches, counts = ReconciliationService.reconcile(
        perfect_match_dataset,
        SystemName.CORE,
        SystemName.GATEWAY
    )
    
    assert run.matched_count == 2
    assert run.mismatched_count == 0
    assert len(mismatches) == 0
    assert counts["MISSING_IN_A"] == 0
    assert counts["MISSING_IN_B"] == 0


def test_missing_in_b(missing_in_b_dataset):
    """Test reconciliation with transactions missing in system B."""
    run, mismatches, counts = ReconciliationService.reconcile(
        missing_in_b_dataset,
        SystemName.CORE,
        SystemName.GATEWAY
    )
    
    assert run.mismatched_count == 1
    assert len(mismatches) == 1
    assert mismatches[0].type.value == "MISSING_IN_B"
    assert mismatches[0].txn_external_id == "TXN001"
    assert counts["MISSING_IN_B"] == 1


def test_missing_in_a(missing_in_a_dataset):
    """Test reconciliation with transactions missing in system A."""
    run, mismatches, counts = ReconciliationService.reconcile(
        missing_in_a_dataset,
        SystemName.CORE,
        SystemName.GATEWAY
    )
    
    assert run.mismatched_count == 1
    assert len(mismatches) == 1
    assert mismatches[0].type.value == "MISSING_IN_A"
    assert mismatches[0].txn_external_id == "TXN002"
    assert counts["MISSING_IN_A"] == 1


def test_amount_mismatch(amount_mismatch_dataset):
    """Test reconciliation with amount mismatches."""
    run, mismatches, counts = ReconciliationService.reconcile(
        amount_mismatch_dataset,
        SystemName.CORE,
        SystemName.GATEWAY
    )
    
    assert run.mismatched_count == 1
    assert len(mismatches) == 1
    assert mismatches[0].type.value == "AMOUNT_MISMATCH"
    assert mismatches[0].amount_a == 1000.0
    assert mismatches[0].amount_b == 1001.0
    assert counts["AMOUNT_MISMATCH"] == 1


def test_timestamp_mismatch(timestamp_mismatch_dataset):
    """Test reconciliation with timestamp mismatches."""
    run, mismatches, counts = ReconciliationService.reconcile(
        timestamp_mismatch_dataset,
        SystemName.CORE,
        SystemName.GATEWAY,
        timestamp_tolerance_seconds=2
    )
    
    assert run.mismatched_count == 1
    assert len(mismatches) == 1
    assert mismatches[0].type.value == "TIMESTAMP_MISMATCH"
    assert counts["TIMESTAMP_MISMATCH"] == 1


def test_status_mismatch(status_mismatch_dataset):
    """Test reconciliation with status mismatches."""
    run, mismatches, counts = ReconciliationService.reconcile(
        status_mismatch_dataset,
        SystemName.CORE,
        SystemName.GATEWAY
    )
    
    assert run.mismatched_count == 1
    assert len(mismatches) == 1
    assert mismatches[0].type.value == "STATUS_MISMATCH"
    assert mismatches[0].status_a == "SUCCESS"
    assert mismatches[0].status_b == "FAILED"
    assert counts["STATUS_MISMATCH"] == 1

