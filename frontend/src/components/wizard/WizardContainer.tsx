import { useState } from 'react';
import Step1_TripBasics from '../../pages/Step1_TripBasics';
import Step2_YouAndPlans from '../../pages/Step2_YouAndPlans';
import Step3_Results from '../../pages/Step3_Results';
import StepIndicator from './StepIndicator';
import AccountPanel from '../account/AccountPanel';
import type { TripInput, TripAnalysisResponse } from '../../types/index';
import { useTripAnalysis } from '../../hooks/useTripAnalysis';
import { useAccount } from '../../hooks/useAccount';

export default function WizardContainer() {
  const [currentStep, setCurrentStep] = useState(1);
  const [tripData, setTripData] = useState<Partial<TripInput>>({});
  const { analyzeTrip, loading, error, result } = useTripAnalysis();
  const account = useAccount();
  const [savingTrip, setSavingTrip] = useState(false);
  const [savedFlag, setSavedFlag] = useState(false);

  const handleStep1Complete = (data: Partial<TripInput>) => {
    setTripData({ ...tripData, ...data });
    setCurrentStep(2);
  };

  const handleStep2Complete = async (data: Partial<TripInput>) => {
    const fullData = { ...tripData, ...data } as TripInput;
    setTripData(fullData);

    // Analyze trip
    await analyzeTrip(fullData);
    setCurrentStep(3);
  };

  const handleSaveTripMemory = async (analysis: TripAnalysisResponse) => {
    if (!account.profile) {
      return;
    }
    setSavingTrip(true);
    try {
      const route_preview = analysis.trip_overview.segments.map((seg) => seg.city).join(' → ');
      const activities = (tripData.activities as string[]) ?? [];
      await account.saveTripMemory({
        label: analysis.trip_overview.segments[0]?.city
          ? `${analysis.trip_overview.segments[0]?.city} comfort run`
          : 'Saved trip',
        route_preview: route_preview || 'Custom route',
        activities,
        packing_note: analysis.packing_plan.summary,
      });
      setSavedFlag(true);
      setTimeout(() => setSavedFlag(false), 2500);
    } finally {
      setSavingTrip(false);
    }
  };

  return (
    <div className="min-h-screen bg-transparent py-12 px-4 text-slate-100">
      <div className="mx-auto flex max-w-6xl flex-col gap-6 lg:flex-row">
        <section className="flex-1 space-y-6">
          <header className="rounded-3xl border border-white/10 bg-slate-900/70 p-6 shadow-[0_25px_80px_rgba(2,6,23,0.45)]">
            <div className="flex flex-col gap-2">
              <p className="text-xs uppercase tracking-[0.4em] text-slate-500">Body Comfort Lab</p>
              <h1 className="text-3xl font-semibold text-white">Agentic travel console</h1>
              <p className="text-sm text-slate-400">
                Feed Gemini your route, biometrics, and preferences. We return a practical comfort stack plus saved insights.
              </p>
            </div>
            <TripSnapshotCard tripData={tripData} />
          </header>

          {currentStep < 3 && <StepIndicator currentStep={currentStep} totalSteps={3} />}

          {currentStep === 1 && <Step1_TripBasics onComplete={handleStep1Complete} />}

          {currentStep === 2 && (
            <Step2_YouAndPlans onComplete={handleStep2Complete} onBack={() => setCurrentStep(1)} />
          )}

          {currentStep === 3 && (
            <Step3_Results
              result={result}
              loading={loading}
              error={error}
              onRestart={() => {
                setCurrentStep(1);
                setTripData({});
              }}
              canSave={Boolean(account.profile && result)}
              onSave={result ? () => handleSaveTripMemory(result) : undefined}
              saving={savingTrip}
              saved={savedFlag}
            />
          )}
        </section>

        <div className="lg:w-[320px]">
          <AccountPanel
            profile={account.profile}
            loading={account.loading}
            error={account.error}
            onLogin={account.login}
            onLogout={account.logout}
          />
        </div>
      </div>
    </div>
  );
}

function TripSnapshotCard({ tripData }: { tripData: Partial<TripInput> }) {
  const segments = tripData.segments ?? [];
  if (!tripData.origin && segments.length === 0) {
    return (
      <div className="mt-4 rounded-2xl border border-dashed border-white/20 p-4 text-sm text-slate-400">
        Start entering your route to see live context here.
      </div>
    );
  }

  return (
    <div className="mt-4 rounded-2xl border border-white/10 bg-white/5 p-4 text-sm text-slate-200">
      <div className="flex items-center justify-between text-xs uppercase tracking-[0.3em] text-slate-500">
        <span>Route preview</span>
        {tripData.luggage_limit_kg && (
          <span className="text-slate-300">{tripData.luggage_limit_kg} kg cap</span>
        )}
      </div>
      <p className="mt-2 text-base font-semibold text-white">
        {tripData.origin?.city || 'Origin pending'} →{' '}
        {segments.map((seg) => seg.city || '…').join(' → ') || 'Destination pending'}
      </p>
      <ul className="mt-2 space-y-1 text-xs text-slate-400">
        {segments.map((seg, idx) => (
          <li key={`${seg.city}-${idx}`}>
            Stop {idx + 1}: {seg.city || 'City'}{' '}
            {seg.arrival_date && seg.departure_date && (
              <span>
                ({seg.arrival_date} → {seg.departure_date})
              </span>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}
