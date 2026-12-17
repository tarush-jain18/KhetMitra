export interface SearchRequest {
  query: string;
  language: string;
  crop?: string;
  topic?: string;
  category?: string;
  advisory_language?: string;
  limit?: number;
}

export interface SimilarQuestion {
  id: string;
  question: string;
  language: string;
  relevance: number;
}

export interface Advisory {
  id: string;
  crop: string;
  topic: string;
  language: string;
  content: string;
  source_name: string;
  source_url: string;
  source_license: string;
  category: string;
  metadata: Record<string, unknown>;
  embedding_model?: string;
  verification_status?: string;
  relevance?: number;
  created_at?: string;
}

export interface SearchResponse {
  query: string;
  results: Advisory[];
  similar_questions: SimilarQuestion[];
  latency_ms: number;
  message: string | null;
}

export interface AdvisoryListResponse {
  items: Advisory[];
  count: number;
}

export interface ExpertRequest {
  id: string;
  question: string;
  language: string;
  contact: string | null;
  status: 'pending' | 'reviewed' | string;
  reply: string | null;
  created_at: string;
}
