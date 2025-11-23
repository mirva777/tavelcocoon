import React, { useState } from 'react';
import type { DietPreferences } from '../types/index';
import Card from '../components/shared/Card';
import Button from '../components/shared/Button';

interface Props {
  onComplete: (data: any) => void;
  onBack: () => void;
}

const ACTIVITY_OPTIONS = [
  { value: 'skiing', label: 'Skiing / Snow Sports' },
  { value: 'hiking', label: 'Hiking / Outdoor' },
  { value: 'beach', label: 'Beach / Swimming' },
  { value: 'city_exploration', label: 'City Exploration' },
  { value: 'business', label: 'Business / Office' },
  { value: 'religious_visits', label: 'Religious Visits' },
  { value: 'nightlife', label: 'Nightlife' },
  { value: 'other', label: 'Other' },
];

export default function Step2_YouAndPlans({ onComplete, onBack }: Props) {
  const [activities, setActivities] = useState<string[]>([]);
  const [customActivity, setCustomActivity] = useState('');
  const [diet, setDiet] = useState<DietPreferences>({
    pattern: 'omnivore',
    needs_halal: false,
    avoids_pork: false,
    avoids_beef: false,
    lactose_intolerant: false,
    gluten_sensitive: false,
    openness: 'medium',
  });
  const [selfie, setSelfie] = useState<string | null>(null);

  const toggleActivity = (activity: string) => {
    setActivities(prev =>
      prev.includes(activity)
        ? prev.filter(a => a !== activity)
        : [...prev, activity]
    );
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      const reader = new FileReader();
      reader.onloadend = () => {
        setSelfie(reader.result as string);
      };
      reader.readAsDataURL(file);
    }
  };

  const handleSubmit = () => {
    if (activities.length === 0) {
      alert('Please select at least one activity');
      return;
    }

    // Include custom activity if "Other" is selected
    const finalActivities = activities.includes('other') && customActivity
      ? [...activities.filter(a => a !== 'other'), customActivity]
      : activities;

    onComplete({
      activities: finalActivities,
      diet,
      selfie_base64: selfie,
    });
  };

  return (
    <Card className="p-8 max-w-3xl">
      <div className="border-b border-white/5 pb-6">
        <p className="text-xs uppercase tracking-[0.4em] text-slate-500">Step 02</p>
        <h2 className="mt-2 text-3xl font-semibold text-white">Feed the comfort model</h2>
        <p className="text-sm text-slate-400">
          Activities drive wardrobe tags, diet tunes the food graph, and the selfie unlocks micro-climate advice.
        </p>
      </div>

      {/* Activities */}
      <div className="mt-8">
        <label className="block text-sm font-semibold text-white mb-3">
          What activities will you be doing? *
        </label>
        <div className="flex flex-wrap gap-3">
          {ACTIVITY_OPTIONS.map(activity => (
            <button
              key={activity.value}
              type="button"
              onClick={() => toggleActivity(activity.value)}
              className={`rounded-2xl border px-4 py-2 text-sm font-semibold transition ${
                activities.includes(activity.value)
                  ? 'border-emerald-300/60 bg-emerald-400/10 text-white'
                  : 'border-white/10 text-slate-400 hover:border-white/40'
              }`}
            >
              {activity.label}
            </button>
          ))}
        </div>

        {/* Custom activity input */}
        {activities.includes('other') && (
          <div className="mt-3">
            <input
              type="text"
              value={customActivity}
              onChange={(e) => setCustomActivity(e.target.value)}
              placeholder="Drop your custom activity"
              className="w-full px-4 py-3 placeholder:text-slate-500"
            />
          </div>
        )}
      </div>

      <div className="mt-8 grid gap-6 md:grid-cols-2">
        {/* Diet Pattern */}
        <div>
          <label className="block text-sm font-semibold text-white mb-2">
            Dietary pattern
          </label>
          <select
            value={diet.pattern}
            onChange={(e) => setDiet({ ...diet, pattern: e.target.value as any })}
            className="w-full px-4 py-3 bg-slate-900/40"
          >
            <option value="omnivore">Omnivore</option>
            <option value="vegetarian">Vegetarian</option>
            <option value="vegan">Vegan</option>
            <option value="pescatarian">Pescatarian</option>
          </select>
        </div>

        {/* Food Openness */}
        <div>
          <label className="block text-sm font-semibold text-white mb-2">
            Food adventure level
          </label>
          <select
            value={diet.openness}
            onChange={(e) => setDiet({ ...diet, openness: e.target.value as any })}
            className="w-full px-4 py-3 bg-slate-900/40"
          >
            <option value="low">I prefer food similar to home</option>
            <option value="medium">I'm open to trying new things</option>
            <option value="high">I love adventurous eating!</option>
          </select>
        </div>
      </div>

      {/* Dietary Restrictions */}
      <div className="mt-6">
        <label className="block text-sm font-semibold text-white mb-3">
          Dietary needs (check all that apply)
        </label>
        <div className="grid gap-3 md:grid-cols-2">
          {[
            { key: 'needs_halal', label: 'Halal' },
            { key: 'avoids_pork', label: 'No pork' },
            { key: 'avoids_beef', label: 'No beef' },
            { key: 'lactose_intolerant', label: 'Lactose-free' },
            { key: 'gluten_sensitive', label: 'Gluten-free' },
          ].map(({ key, label }) => (
            <label key={key} className="flex items-center gap-3 rounded-2xl border border-white/10 bg-slate-900/40 p-3 text-sm text-slate-200 cursor-pointer">
              <input
                type="checkbox"
                checked={diet[key as keyof DietPreferences] as boolean}
                onChange={(e) => setDiet({ ...diet, [key]: e.target.checked })}
                className="h-4 w-4 accent-indigo-500"
              />
              {label}
            </label>
          ))}
        </div>
      </div>

      {/* Selfie Upload */}
      <div className="mt-8">
        <label className="block text-sm font-semibold text-white mb-2">
          Optional · Upload a selfie for skin comfort tuning
        </label>
        <div className="rounded-2xl border-2 border-dashed border-white/20 p-4 text-sm text-slate-400">
          <input
            type="file"
            accept="image/*"
            onChange={handleFileChange}
            className="block w-full cursor-pointer text-sm text-slate-400
              file:mr-4 file:rounded-2xl file:border-0
              file:bg-indigo-500 file:px-4 file:py-2 file:text-white
              hover:file:bg-indigo-400"
          />
          {selfie && (
            <p className="mt-2 flex items-center gap-2 text-xs text-emerald-300">
              <span>✓</span> Selfie synced · comfort analysis unlocked
            </p>
          )}
        </div>
      </div>

      <div className="mt-8 flex flex-col gap-8 md:flex-row">
        <div className="flex-1 rounded-2xl border border-white/10 bg-slate-900/50 p-4 text-sm text-slate-300">
          <p className="font-semibold text-white">Gemini comfort lens</p>
          <p className="text-slate-400">
            We cross weather, humidity, and your selfie to build an adaptive skincare + hydration kit.
          </p>
        </div>
        <div className="flex flex-1 gap-3">
          <Button onClick={onBack} variant="secondary" className="flex-1">
            Back
          </Button>
          <Button onClick={handleSubmit} className="flex-1">
            Run analysis
          </Button>
        </div>
      </div>
    </Card>
  );
}
