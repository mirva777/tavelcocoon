import type { TripAnalysisResponse } from '../types/index';
import TripOverviewCard from '../components/results/TripOverviewCard';
import PackingPlanCard from '../components/results/PackingPlanCard';
import PlaneOutfitCard from '../components/results/PlaneOutfitCard';
import ComfortAnalysisCard from '../components/results/ComfortAnalysisCard';
import FoodCultureCard from '../components/results/FoodCultureCard';
import GeminiBrainwavesCard from '../components/results/GeminiBrainwavesCard';
import Button from '../components/shared/Button';

interface Props {
  result: TripAnalysisResponse | null;
  loading: boolean;
  error: string | null;
  onRestart: () => void;
  canSave?: boolean;
  onSave?: () => Promise<void>;
  saving?: boolean;
  saved?: boolean;
}

export default function Step3_Results({
  result,
  loading,
  error,
  onRestart,
  canSave,
  onSave,
  saving,
  saved,
}: Props) {
  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center rounded-3xl border border-white/10 bg-slate-900/70 py-20">
        <div className="mb-4 inline-flex h-16 w-16 items-center justify-center rounded-full border-2 border-white/10">
          <div className="h-10 w-10 animate-spin rounded-full border-2 border-indigo-400 border-t-transparent" />
        </div>
        <p className="text-lg font-semibold text-white">Gemini is stitching your plan...</p>
        <p className="mt-2 text-sm text-slate-400">We blend climate, wardrobe graphs, and dietary intent.</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="text-center rounded-3xl border border-rose-500/40 bg-rose-500/10 py-16">
        <div className="text-4xl mb-4">⚠️</div>
        <p className="mb-2 text-lg font-semibold text-white">Something went off track</p>
        <p className="text-sm text-slate-300">Error: {error}</p>
        <p className="mt-2 text-sm text-slate-400">Please retry. No data was lost.</p>
        <div className="mt-6 flex justify-center">
          <Button onClick={onRestart}>Try again</Button>
        </div>
      </div>
    );
  }

  if (!result) {
    return null;
  }

  return (
    <div className="space-y-8">
      <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-6 text-center">
        <p className="text-xs uppercase tracking-[0.4em] text-slate-500">Step 03</p>
        <h2 className="mt-2 text-3xl font-semibold text-white">
          Integrated comfort plan ready
        </h2>
        <p className="mt-2 text-sm text-slate-400">
          Packing, climate, comfort and food engines aligned. Gemini adds speculative wow-moments for demo impact.
        </p>
      </div>

      <TripOverviewCard data={result.trip_overview} dailyClimate={result.daily_climate} />
      <GeminiBrainwavesCard ideas={result.ai_brainwaves} />
      <PackingPlanCard data={result.packing_plan} />
      <PlaneOutfitCard data={result.plane_outfit} />
      <ComfortAnalysisCard data={result.comfort_analysis} />
      <FoodCultureCard data={result.food_guidance} />

      <div className="flex flex-col items-center gap-3 pt-6 md:flex-row md:justify-between">
        <div className="flex items-center gap-3">
          <Button
            onClick={() => onSave && onSave()}
            disabled={!canSave || saving}
          >
            {saved ? 'Saved ✔' : saving ? 'Saving…' : 'Save to my trips'}
          </Button>
          {!canSave && (
            <p className="text-xs text-slate-400">Sign in to store this plan.</p>
          )}
        </div>
        <Button onClick={onRestart} variant="secondary">
          Plan another trip
        </Button>
      </div>
    </div>
  );
}
