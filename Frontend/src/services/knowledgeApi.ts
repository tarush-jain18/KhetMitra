import { apiClient } from './apiClient';
import type {
  Advisory,
  AdvisoryListResponse,
  ExpertRequest,
  SearchRequest,
  SearchResponse,
} from '../types/api';

export async function searchAdvisories(
  request: SearchRequest,
): Promise<SearchResponse> {
  const { data } = await apiClient.post<SearchResponse>('/api/search', request);
  return data;
}

export async function submitExpertRequest(payload: {
  question: string;
  language: string;
  contact?: string;
}): Promise<{ id: string; status: string; message: string }> {
  const { data } = await apiClient.post('/api/expert/requests', payload);
  return data;
}

export async function listAdvisories(): Promise<AdvisoryListResponse> {
  const { data } = await apiClient.get<AdvisoryListResponse>('/api/advisories');
  return data;
}

export async function createAdvisory(
  payload: Omit<Advisory, 'id' | 'relevance' | 'created_at' | 'verification_status' | 'embedding_model'>,
  adminToken: string,
): Promise<Advisory> {
  const { data } = await apiClient.post<Advisory>('/api/advisories', payload, {
    headers: { 'X-Admin-Token': adminToken },
    timeout: 45_000,
  });
  return data;
}

export async function listExpertRequests(
  adminToken: string,
): Promise<ExpertRequest[]> {
  const { data } = await apiClient.get<{ items: ExpertRequest[] }>(
    '/api/expert/requests',
    { headers: { 'X-Admin-Token': adminToken } },
  );
  return data.items;
}

export async function replyToExpertRequest(
  id: string,
  reply: string,
  adminToken: string,
): Promise<void> {
  await apiClient.post(
    `/api/expert/requests/${encodeURIComponent(id)}/reply`,
    { reply },
    { headers: { 'X-Admin-Token': adminToken } },
  );
}
