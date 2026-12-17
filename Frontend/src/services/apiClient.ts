
import axios, { AxiosError } from 'axios';

export const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000',
  timeout: 35_000,
  headers: {
    Accept: 'application/json',
    'Content-Type': 'application/json',
  },
});

export function errorMessage(error: unknown, fallback: string): string {
  if (error instanceof AxiosError) {
    const detail = error.response?.data?.detail;
    if (typeof detail === 'string' && detail.trim()) return detail;
    if (!error.response) {
      return 'Cannot connect to KhetMitra. Check that the FastAPI backend is running.';
    }
  }
  return fallback;
}
