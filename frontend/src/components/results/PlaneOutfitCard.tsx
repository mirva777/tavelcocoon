interface Props {
  data: {
    suggestions: string[];
  };
}

export default function PlaneOutfitCard({ data }: Props) {
  return (
    <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-6">
      <div className="flex items-center justify-between gap-4">
        <div>
          <p className="text-xs uppercase tracking-[0.4em] text-slate-500">Transit mode</p>
          <h3 className="text-2xl font-semibold text-white">Plane outfit system</h3>
        </div>
        <span className="text-2xl">✈️</span>
      </div>

      <div className="mt-5 space-y-3">
        {data.suggestions.map((suggestion, idx) => (
          <div
            key={idx}
            className="flex items-start gap-3 rounded-2xl border border-white/10 bg-white/5 p-4 text-sm text-slate-200"
          >
            <div className="flex h-8 w-8 items-center justify-center rounded-full border border-white/10 text-xs text-slate-400">
              {idx + 1}
            </div>
            <p>{suggestion}</p>
          </div>
        ))}
      </div>

      <div className="mt-5 rounded-2xl border border-cyan-400/30 bg-cyan-500/10 p-4 text-sm text-cyan-50">
        <p className="font-semibold">Pro routing</p>
        <p className="text-cyan-100">
          Wear the heaviest item and keep quick-change layers in your personal item. Gemini already baked the climate delta
          into these steps.
        </p>
      </div>
    </div>
  );
}
