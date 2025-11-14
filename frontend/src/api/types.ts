/**
 * TypeScript types matching backend Pydantic schemas.
 */

export enum SystemName {
  CORE = "CORE",
  GATEWAY = "GATEWAY",
}

export enum TransactionStatus {
  SUCCESS = "SUCCESS",
  FAILED = "FAILED",
  PENDING = "PENDING",
}

export enum MismatchType {
  MISSING_IN_A = "MISSING_IN_A",
  MISSING_IN_B = "MISSING_IN_B",
  AMOUNT_MISMATCH = "AMOUNT_MISMATCH",
  TIMESTAMP_MISMATCH = "TIMESTAMP_MISMATCH",
  STATUS_MISMATCH = "STATUS_MISMATCH",
}

export interface Transaction {
  id: number;
  external_id: string;
  system_name: SystemName;
  amount: number;
  currency: string;
  timestamp: string;
  status: TransactionStatus;
  raw_payload?: string;
  ingested_at: string;
}

export interface ReconciliationRequest {
  system_a: SystemName;
  system_b: SystemName;
  timestamp_tolerance_seconds?: number;
}

export interface ReconciliationResponse {
  run_id: number;
  total_a: number;
  total_b: number;
  matched_count: number;
  mismatched_count: number;
  mismatch_type_counts: Record<string, number>;
}

export interface Mismatch {
  id: number;
  reconciliation_run_id: number;
  txn_external_id: string;
  system_a_present: boolean;
  system_b_present: boolean;
  amount_a?: number;
  amount_b?: number;
  timestamp_a?: string;
  timestamp_b?: string;
  status_a?: string;
  status_b?: string;
  type: MismatchType;
  details?: string;
}

export interface ReconciliationRun {
  id: number;
  started_at: string;
  finished_at?: string;
  system_a: string;
  system_b: string;
  total_a: number;
  total_b: number;
  matched_count: number;
  mismatched_count: number;
}

export interface SystemStats {
  system_name: string;
  total_transactions: number;
}

export interface MismatchTimeSeries {
  time_bucket: string;
  count: number;
  type: string;
}

export interface StatsSummary {
  total_transactions_per_system: SystemStats[];
  total_reconciliations: number;
  latest_run?: {
    id: number;
    started_at: string;
    finished_at?: string;
    system_a: string;
    system_b: string;
    total_a: number;
    total_b: number;
    matched_count: number;
    mismatched_count: number;
  };
  mismatches_by_type: Record<string, number>;
  mismatches_over_time: MismatchTimeSeries[];
}

