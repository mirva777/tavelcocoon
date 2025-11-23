import { useState } from 'react';
import type { Location, TripSegment } from '../types/index';
import Card from '../components/shared/Card';
import Button from '../components/shared/Button';

interface Props {
  onComplete: (data: any) => void;
}

export default function Step1_TripBasics({ onComplete }: Props) {
  const [origin, setOrigin] = useState<Location>({ city: '' });
  const [segments, setSegments] = useState<TripSegment[]>([
    { city: '', arrival_date: '', departure_date: '' }
  ]);
  const [luggageLimit, setLuggageLimit] = useState(20);
  const [useCurrentLocation, setUseCurrentLocation] = useState(false);

  const handleAddSegment = () => {
    setSegments([...segments, { city: '', arrival_date: '', departure_date: '' }]);
  };

  const handleRemoveSegment = (index: number) => {
    if (segments.length > 1) {
      setSegments(segments.filter((_, i) => i !== index));
    }
  };

  const handleSegmentChange = (index: number, field: keyof TripSegment, value: string) => {
    const updated = [...segments];
    updated[index] = { ...updated[index], [field]: value };
    setSegments(updated);
  };

  const handleSubmit = () => {
    // Validate
    if (!useCurrentLocation && !origin.city) {
      alert('Please enter your origin city');
      return;
    }
    if (segments.some(seg => !seg.city || !seg.arrival_date || !seg.departure_date)) {
      alert('Please fill in all destination fields');
      return;
    }

    onComplete({
      origin: useCurrentLocation ? { city: 'Current Location' } : origin,
      segments,
      luggage_limit_kg: luggageLimit,
    });
  };

  return (
    <Card className="p-8">
      <div className="flex flex-col gap-2 border-b border-white/5 pb-6">
        <p className="text-xs uppercase tracking-[0.4em] text-slate-500">Step 01</p>
        <h2 className="text-3xl font-semibold text-white">Plot your route</h2>
        <p className="text-sm text-slate-400">
          Locations and dates fuel the climate engine, route shocks, and what Gemini validates in packing.
        </p>
      </div>

      <div className="mt-8 space-y-8">
        {/* Origin */}
        <div>
          <label className="block text-sm font-semibold text-white">Starting from</label>
          <p className="text-xs text-slate-500 mb-3">Lock this so we can contrast departure vs arrival temperatures.</p>
          <div className="flex items-center gap-3 text-sm text-slate-300 mb-3">
            <input
              type="checkbox"
              checked={useCurrentLocation}
              onChange={(e) => setUseCurrentLocation(e.target.checked)}
              className="h-4 w-4 accent-indigo-500"
            />
            Use my current location
          </div>
          {!useCurrentLocation && (
            <input
              type="text"
              value={origin.city}
              onChange={(e) => setOrigin({ city: e.target.value })}
              placeholder="e.g., Tashkent"
              className="w-full px-4 py-3 placeholder:text-slate-500"
            />
          )}
        </div>

        {/* Destinations */}
        <div>
          <label className="block text-sm font-semibold text-white">Destinations</label>
          <p className="text-xs text-slate-500 mb-4">
            Climate analysis runs per stop. Gemini also compares these to predict wardrobe gaps.
          </p>
          <div className="space-y-4">
            {segments.map((seg, idx) => (
              <div key={idx} className="rounded-2xl border border-white/10 bg-slate-900/60 p-4">
                <div className="flex items-center justify-between text-xs uppercase tracking-[0.3em] text-slate-500 mb-3">
                  <span>Stop {idx + 1}</span>
                  {segments.length > 1 && (
                    <button
                      onClick={() => handleRemoveSegment(idx)}
                      className="text-rose-300 hover:text-rose-200"
                    >
                      Remove
                    </button>
                  )}
                </div>
                <div className="grid gap-3 md:grid-cols-3">
                  <input
                    type="text"
                    value={seg.city}
                    onChange={(e) => handleSegmentChange(idx, 'city', e.target.value)}
                    placeholder="City"
                    className="px-4 py-3 placeholder:text-slate-500"
                  />
                  <input
                    type="date"
                    value={seg.arrival_date}
                    onChange={(e) => handleSegmentChange(idx, 'arrival_date', e.target.value)}
                    className="px-4 py-3"
                  />
                  <input
                    type="date"
                    value={seg.departure_date}
                    onChange={(e) => handleSegmentChange(idx, 'departure_date', e.target.value)}
                    className="px-4 py-3"
                  />
                </div>
              </div>
            ))}
          </div>
          <button
            onClick={handleAddSegment}
            className="mt-4 text-sm font-semibold text-indigo-300 hover:text-indigo-100"
          >
            + Add another destination
          </button>
        </div>

        {/* Luggage Limit */}
        <div className="rounded-2xl border border-white/5 bg-slate-900/50 p-4">
          <div className="flex items-center justify-between text-sm text-slate-300">
            <span>Luggage limit</span>
            <span className="text-lg font-semibold text-white">{luggageLimit} kg</span>
          </div>
          <input
            type="range"
            min="7"
            max="30"
            value={luggageLimit}
            onChange={(e) => setLuggageLimit(Number(e.target.value))}
            className="mt-4 w-full accent-cyan-400"
          />
          <div className="mt-2 flex justify-between text-xs text-slate-500">
            <span>7 kg (cabin)</span>
            <span>30 kg (checked)</span>
          </div>
        </div>

        <div className="rounded-2xl border border-white/5 bg-gradient-to-r from-indigo-500/10 to-cyan-500/10 p-4 text-sm text-slate-200">
          <p className="font-semibold text-white">Auto climate sweep</p>
          <p className="text-slate-400">
            Once this step is locked, we pull 10-day forecasts per city, detect climate shocks, and feed Gemini the
            itinerary matrix.
          </p>
        </div>
      </div>

      <Button onClick={handleSubmit} className="mt-8 w-full">
        Next · Feed Gemini your context
      </Button>
    </Card>
  );
}
