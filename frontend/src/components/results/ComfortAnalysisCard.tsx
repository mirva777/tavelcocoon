import type { ComfortRisk, ComfortKitItem } from '../../types/index';

interface Props {
  data: {
    risks: ComfortRisk;
    kit_items: ComfortKitItem[];
    summary: string;
  };
}

export default function ComfortAnalysisCard({ data }: Props) {
  const riskLevel = (value: number) => {
    if (value < 0.3) return { label: 'Low', bar: 'bg-emerald-400', chip: 'text-emerald-200 border-emerald-500/40' };
    if (value < 0.7) return { label: 'Medium', bar: 'bg-amber-400', chip: 'text-amber-200 border-amber-500/40' };
    return { label: 'High', bar: 'bg-rose-400', chip: 'text-rose-200 border-rose-500/40' };
  };

  const risks = [
    { label: 'Skin Dryness', value: data.risks.skin_dryness, icon: '🧴' },
    { label: 'Lip Dryness', value: data.risks.lip_dryness, icon: '💋' },
    { label: 'UV Risk', value: data.risks.uv_risk, icon: '☀️' },
    { label: 'Throat Dryness', value: data.risks.throat_dryness, icon: '💧' },
  ];

  return (
    <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-6">
      <div className="flex items-center justify-between gap-4">
        <div>
          <p className="text-xs uppercase tracking-[0.4em] text-slate-500">Comfort lab</p>
          <h3 className="text-2xl font-semibold text-white">Body response forecast</h3>
        </div>
        <span className="text-2xl">💆</span>
      </div>

      <div className="mt-4 rounded-2xl border border-white/10 bg-white/5 p-4 text-sm text-slate-200">
        {data.summary}
      </div>

      <div className="mt-6">
        <p className="text-sm font-semibold text-white">Risks radar</p>
        <div className="mt-3 grid gap-3 md:grid-cols-2">
          {risks.map((risk, idx) => {
            const level = riskLevel(risk.value);
            return (
              <div key={idx} className="rounded-2xl border border-white/10 bg-slate-900/60 p-4">
                <div className="flex items-center justify-between text-sm text-slate-300">
                  <div className="flex items-center gap-2">
                    <span>{risk.icon}</span>
                    <span>{risk.label}</span>
                  </div>
                  <span className={`rounded-full border px-2 py-0.5 text-[10px] uppercase tracking-[0.3em] ${level.chip}`}>
                    {level.label}
                  </span>
                </div>
                <div className="mt-3 h-2 w-full rounded-full bg-white/10">
                  <div className={`h-2 rounded-full ${level.bar}`} style={{ width: `${risk.value * 100}%` }} />
                </div>
                <p className="mt-2 text-right text-xs text-slate-500">{Math.round(risk.value * 100)}%</p>
              </div>
            );
          })}
        </div>
      </div>

      <div className="mt-6">
        <p className="text-sm font-semibold text-white">Comfort kit</p>
        <div className="mt-3 space-y-3">
          {data.kit_items.map((item, idx) => (
            <div key={idx} className="rounded-2xl border border-white/10 bg-white/5 p-4">
              <p className="text-base font-semibold text-white">{item.name}</p>
              <p className="text-sm text-slate-400">{item.reason}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
