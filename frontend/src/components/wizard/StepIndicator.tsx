import React from 'react';

interface Props {
  currentStep: number;
  totalSteps: number;
}

export default function StepIndicator({ currentStep, totalSteps }: Props) {
  return (
    <div className="mb-6">
      <div className="flex items-center gap-4">
        {Array.from({ length: totalSteps }).map((_, index) => {
          const stepNumber = index + 1;
          const isActive = stepNumber === currentStep;
          const isCompleted = stepNumber < currentStep;

          return (
            <React.Fragment key={stepNumber}>
              <div className="flex flex-col items-center gap-2">
                <div
                  className={`flex h-11 w-11 items-center justify-center rounded-2xl border text-sm font-semibold transition ${
                    isCompleted
                      ? 'border-emerald-400/60 bg-emerald-400/10 text-white'
                      : isActive
                      ? 'border-white/70 bg-white/10 text-white'
                      : 'border-white/10 text-slate-500'
                  }`}
                >
                  {isCompleted ? '✓' : stepNumber}
                </div>
              </div>
              {stepNumber < totalSteps && (
                <div className="flex-1 h-px bg-gradient-to-r from-white/40 to-transparent" />
              )}
            </React.Fragment>
          );
        })}
      </div>
      <div className="mt-3 flex justify-between text-[11px] uppercase tracking-[0.3em] text-slate-500">
        <span>Map</span>
        <span>Preferences</span>
        <span>Gemini Lab</span>
      </div>
    </div>
  );
}
