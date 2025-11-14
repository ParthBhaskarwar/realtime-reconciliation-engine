/**
 * API client for backend communication.
 */
import axios from 'axios';
import type {
  ReconciliationRequest,
  ReconciliationResponse,
  Mismatch,
  ReconciliationRun,
  StatsSummary,
  SystemName,
  MismatchType,
} from './types';

const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const uploadCsv = async (systemName: SystemName, file: File): Promise<{ message: string; count: number }> => {
  const formData = new FormData();
  formData.append('file', file);

  const response = await apiClient.post(`/api/ingest/${systemName}`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });

  return response.data;
};

export const runReconciliation = async (
  payload: ReconciliationRequest
): Promise<ReconciliationResponse> => {
  const response = await apiClient.post('/api/reconcile', payload);
  return response.data;
};

export const getSummaryStats = async (): Promise<StatsSummary> => {
  const response = await apiClient.get('/api/stats/summary');
  return response.data;
};

export const getMismatches = async (
  runId: number,
  filters?: {
    type?: MismatchType;
    page?: number;
    page_size?: number;
  }
): Promise<Mismatch[]> => {
  const params = new URLSearchParams();
  if (filters?.type) params.append('type', filters.type);
  if (filters?.page) params.append('page', filters.page.toString());
  if (filters?.page_size) params.append('page_size', filters.page_size.toString());

  const response = await apiClient.get(`/api/reconcile/${runId}/mismatches?${params.toString()}`);
  return response.data;
};

export const getReconciliationRuns = async (): Promise<ReconciliationRun[]> => {
  const response = await apiClient.get('/api/reconcile/runs');
  return response.data;
};

export default apiClient;

