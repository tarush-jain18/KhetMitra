import { useCallback, useRef, useState } from 'react';
import { errorMessage } from '../services/apiClient';
import { searchAdvisories } from '../services/knowledgeApi';
import type { Advisory, SearchRequest, SimilarQuestion } from '../types/api';

export interface SearchFilters {
  language: string;
  crop: string;
  topic: string;
  advisory_language: string;
  category: string;
}

const initialFilters: SearchFilters = {
  language: 'auto',
  crop: '',
  topic: '',
  advisory_language: '',
  category: '',
};

export function useSearch() {
  const [query, setQueryState] = useState('');
  const [filters, setFilters] = useState<SearchFilters>(initialFilters);
  const [results, setResults] = useState<Advisory[]>([]);
  const [similar, setSimilar] = useState<SimilarQuestion[]>([]);
  const [selectedQuestion, setSelectedQuestion] = useState<string | null>(null);
  const [selectedQuestionData, setSelectedQuestionData] =
    useState<SimilarQuestion | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [latency, setLatency] = useState<number | null>(null);
  const inFlight = useRef(false);

  const setQuery = (value: string) => {
    setQueryState(value);
    if (selectedQuestion !== null && value !== selectedQuestion) {
      setSelectedQuestion(null);
      setSelectedQuestionData(null);
    }
  };

  const updateFilter = (name: keyof SearchFilters, value: string) => {
    setFilters((current) => ({ ...current, [name]: value }));
  };

  const search = useCallback(
    async (value = query, selected: SimilarQuestion | null = null) => {
      const cleanQuery = value.trim();
      if (inFlight.current || cleanQuery.length < 2) return;
      inFlight.current = true;
      if (selected) {
        setSelectedQuestion(selected.question);
        setSelectedQuestionData(selected);
      }
      setLoading(true);
      setError(null);
      setMessage(null);
      setResults([]);
      setSimilar(selected ? [selected] : []);
      setLatency(null);
      try {
        const request: SearchRequest = {
          query: cleanQuery,
          language: filters.language,
          ...(filters.crop.trim() ? { crop: filters.crop.trim() } : {}),
          ...(filters.topic.trim() ? { topic: filters.topic.trim() } : {}),
          ...(filters.category ? { category: filters.category } : {}),
          ...(filters.advisory_language
            ? { advisory_language: filters.advisory_language }
            : {}),
        };
        const response = await searchAdvisories(request);
        const nextSimilar = response.similar_questions ?? [];
        const selectedRow = selected ?? selectedQuestionData;
        if (
          selectedRow &&
          !nextSimilar.some((item) => item.question === selectedRow.question)
        ) {
          nextSimilar.unshift(selectedRow);
        }
        setResults(response.results ?? []);
        setSimilar(nextSimilar);
        setLatency(response.latency_ms ?? null);
        setMessage(response.message ?? null);
      } catch (requestError) {
        setError(
          errorMessage(requestError, 'Search failed. Please try again.'),
        );
      } finally {
        inFlight.current = false;
        setLoading(false);
      }
    },
    [filters, query, selectedQuestionData],
  );

  const searchSimilar = useCallback(
    (question: SimilarQuestion) => {
      if (inFlight.current) return;
      setQueryState(question.question);
      setSelectedQuestion(question.question);
      setSelectedQuestionData(question);
      void search(question.question, question);
    },
    [search],
  );

  return {
    query,
    setQuery,
    filters,
    updateFilter,
    results,
    similar,
    selectedQuestion,
    loading,
    error,
    message,
    latency,
    search,
    searchSimilar,
  };
}
