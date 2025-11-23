import { useState } from 'react';
import Button from '../shared/Button';
import type { Reminder, TripMemory, UserProfile } from '../../types';

interface Props {
  profile: UserProfile | null;
  loading: boolean;
  error: string | null;
  onLogin: (email: string, name?: string) => Promise<void>;
  onLogout: () => void;
}

export default function AccountPanel({ profile, loading, error, onLogin, onLogout }: Props) {
  const [email, setEmail] = useState('');
  const [name, setName] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email) return;
    await onLogin(email, name);
  };

  if (!profile) {
    return (
      <aside className="rounded-3xl border border-white/10 bg-slate-900/60 p-6 shadow-[0_25px_80px_rgba(2,6,23,0.55)]">
        <p className="text-xs uppercase tracking-[0.4em] text-slate-500">Account</p>
        <h2 className="mt-2 text-2xl font-semibold text-white">Sign in to remember trips</h2>
        <p className="text-sm text-slate-400 mb-4">
          Your itineraries, reminders, and favorite packing plans sync across sessions.
        </p>
        <form onSubmit={handleSubmit} className="space-y-3">
          <input
            type="email"
            placeholder="Email address"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full rounded-2xl border border-white/10 bg-slate-900/70 px-4 py-3 text-sm text-white placeholder:text-slate-500"
          />
          <input
            type="text"
            placeholder="Name (optional)"
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="w-full rounded-2xl border border-white/10 bg-slate-900/70 px-4 py-3 text-sm text-white placeholder:text-slate-500"
          />
          <Button disabled={loading} className="w-full">
            {loading ? 'Connecting…' : 'Save my trips'}
          </Button>
          {error && <p className="text-xs text-rose-300">{error}</p>}
        </form>
      </aside>
    );
  }

  return (
    <aside className="space-y-4 rounded-3xl border border-white/10 bg-slate-900/60 p-6 shadow-[0_25px_80px_rgba(2,6,23,0.55)]">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-xs uppercase tracking-[0.4em] text-slate-500">Signed in</p>
          <p className="text-lg font-semibold text-white">{profile.name || profile.email}</p>
          <p className="text-xs text-slate-500">{profile.email}</p>
        </div>
        <Button variant="secondary" onClick={onLogout}>
          Logout
        </Button>
      </div>

      <AccountReminders reminders={profile.reminders} />
      <AccountTrips trips={profile.trips} />
    </aside>
  );
}

function AccountReminders({ reminders }: { reminders: Reminder[] }) {
  if (!reminders || reminders.length === 0) {
    return (
      <div className="rounded-2xl border border-white/10 bg-white/5 p-4 text-sm text-slate-400">
        No reminders yet. Save a trip to start getting gentle nudges.
      </div>
    );
  }

  return (
    <div className="rounded-2xl border border-white/10 bg-white/5 p-4">
      <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Reminders</p>
      <div className="mt-3 space-y-3 text-sm text-slate-200">
        {reminders.map((reminder) => (
          <div key={reminder.reminder_id} className="rounded-xl border border-white/10 bg-slate-900/60 p-3">
            <p className="font-semibold">{reminder.message}</p>
            {reminder.suggested_action && (
              <p className="text-xs text-slate-500 mt-1">{reminder.suggested_action}</p>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

function AccountTrips({ trips }: { trips: TripMemory[] }) {
  if (!trips || trips.length === 0) {
    return (
      <div className="rounded-2xl border border-dashed border-white/20 p-4 text-sm text-slate-400">
        Saved trips appear here for one-tap recall.
      </div>
    );
  }

  return (
    <div>
      <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Recent trips</p>
      <div className="mt-3 space-y-3">
        {trips.map((trip) => (
          <div key={trip.trip_id} className="rounded-2xl border border-white/10 bg-white/5 p-3 text-sm text-slate-200">
            <p className="font-semibold text-white">{trip.label}</p>
            <p className="text-xs text-slate-500">{trip.route_preview}</p>
            {trip.packing_note && <p className="mt-1 text-xs text-slate-400">{trip.packing_note}</p>}
          </div>
        ))}
      </div>
    </div>
  );
}
