import type { FoodGuidance } from '../../types/index';

interface Props {
  data: FoodGuidance[];
}

export default function FoodCultureCard({ data }: Props) {
  const getAvailabilityColor = (level: string) => {
    if (level === 'high') return { chip: 'text-emerald-200 border-emerald-400/40 bg-emerald-500/10' };
    if (level === 'medium') return { chip: 'text-amber-200 border-amber-400/40 bg-amber-500/10' };
    return { chip: 'text-rose-200 border-rose-400/40 bg-rose-500/10' };
  };

  return (
    <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-6">
      <div className="flex items-center justify-between gap-4">
        <div>
          <p className="text-xs uppercase tracking-[0.4em] text-slate-500">Food graph</p>
          <h3 className="text-2xl font-semibold text-white">Culture brief</h3>
        </div>
        <span className="text-2xl">🍽️</span>
      </div>

      <div className="mt-6 space-y-4">
        {data.map((guide, idx) => (
          <div key={idx} className="rounded-2xl border border-white/10 bg-slate-900/60 p-5">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <p className="text-xl font-semibold text-white">{guide.city}</p>
              <div className="flex gap-2 text-xs">
                {[{ label: 'Halal', value: guide.halal_availability }, { label: 'Veg', value: guide.veg_availability }].map((item) => {
                  const colors = getAvailabilityColor(item.value);
                  return (
                    <span
                      key={item.label}
                      className={`rounded-full border px-3 py-1 text-[11px] uppercase tracking-[0.3em] ${colors.chip}`}
                    >
                      {item.label}: {item.value}
                    </span>
                  );
                })}
              </div>
            </div>

            <div className="mt-4">
              <p className="text-xs uppercase tracking-[0.3em] text-slate-500">Safe bets</p>
              <div className="mt-2 flex flex-wrap gap-2 text-sm">
                {guide.safe_cuisines.map((cuisine, i) => (
                  <span key={i} className="rounded-full border border-white/10 px-3 py-1 text-slate-200">
                    {cuisine}
                  </span>
                ))}
              </div>
            </div>

            <div className="mt-4 text-sm text-slate-400">
              <p className="text-xs uppercase tracking-[0.3em] text-slate-500">Search terms</p>
              <div className="mt-2 flex flex-wrap gap-2">
                {guide.search_terms.map((term, i) => (
                  <a
                    key={i}
                    href={`https://www.google.com/search?q=${encodeURIComponent(term)}`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="rounded-full border border-white/10 px-3 py-1 text-xs text-slate-200 hover:border-white/40"
                  >
                    {term}
                  </a>
                ))}
              </div>
            </div>

            <div className="mt-4 grid gap-3 md:grid-cols-2 text-sm text-slate-300">
              <div className="rounded-2xl border border-white/10 bg-white/5 p-3">
                <p className="text-xs uppercase tracking-[0.3em] text-slate-500">Cultural notes</p>
                <p className="mt-1 text-slate-200">{guide.cultural_notes}</p>
              </div>
              <div className="rounded-2xl border border-white/10 bg-white/5 p-3">
                <p className="text-xs uppercase tracking-[0.3em] text-slate-500">Vs. home</p>
                <p className="mt-1 text-slate-200">{guide.comparison_to_origin}</p>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
