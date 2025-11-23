import { useState } from 'react';
import type { TripInput, TripAnalysisResponse } from '../types/index';

export function useTripAnalysis() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<TripAnalysisResponse | null>(null);

  const analyzeTrip = async (input: TripInput) => {
    setLoading(true);
    setError(null);

    try {
      const response = await fetch('http://localhost:8000/api/analyze-trip', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(input),
      });

      if (!response.ok) {
        throw new Error(`API error: ${response.statusText}`);
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setLoading(false);
    }
  };

  return { analyzeTrip, loading, error, result };
}
