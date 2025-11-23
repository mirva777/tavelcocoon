import { useCallback, useEffect, useState } from 'react';
import type { TripMemory, UserProfile } from '../types';

const API_BASE = 'http://localhost:8000';
const STORAGE_KEY = 'bodycomfort-user';

interface SaveTripPayload {
  label: string;
  route_preview: string;
  activities: string[];
  packing_note?: string;
}

export function useAccount() {
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadProfile = useCallback(async (userId: string) => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`${API_BASE}/api/account/dashboard/${userId}`);
      if (!res.ok) throw new Error('Unable to load account dashboard');
      const data: UserProfile = await res.json();
      setProfile(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setLoading(false);
    }
  }, []);

  const login = useCallback(
    async (email: string, name?: string) => {
      setLoading(true);
      setError(null);
      try {
        const res = await fetch(`${API_BASE}/api/account/login`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ email, name }),
        });
        if (!res.ok) throw new Error('Login failed');
        const data: UserProfile = await res.json();
        setProfile(data);
        localStorage.setItem(STORAGE_KEY, data.user_id);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Unknown error');
      } finally {
        setLoading(false);
      }
    },
    []
  );

  const saveTripMemory = useCallback(
    async (payload: SaveTripPayload) => {
      if (!profile) return null;
      try {
        const res = await fetch(`${API_BASE}/api/account/save-trip`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            user_id: profile.user_id,
            ...payload,
          }),
        });
        if (!res.ok) throw new Error('Unable to save trip');
        const newTrip: TripMemory = await res.json();
        await loadProfile(profile.user_id);
        return newTrip;
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Unknown error');
        return null;
      }
    },
    [profile, loadProfile]
  );

  const logout = useCallback(() => {
    localStorage.removeItem(STORAGE_KEY);
    setProfile(null);
  }, []);

  useEffect(() => {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored) {
      loadProfile(stored);
    }
  }, [loadProfile]);

  return {
    profile,
    loading,
    error,
    login,
    logout,
    loadProfile,
    saveTripMemory,
  };
}
