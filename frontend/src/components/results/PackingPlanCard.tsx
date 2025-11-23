import type { PackingItem } from '../../types/index';

interface Props {
  data: {
    must_pack: PackingItem[];
    optional: PackingItem[];
    rent_or_buy: PackingItem[];
    total_weight_kg: number;
    summary: string;
  };
}

export default function PackingPlanCard({ data }: Props) {
  return (
    <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="text-xs uppercase tracking-[0.4em] text-slate-500">Wardrobe engine</p>
          <h3 className="text-2xl font-semibold text-white">Packing plan</h3>
        </div>
        <div className="inline-flex items-center gap-2 rounded-full border border-emerald-400/30 px-4 py-1 text-xs text-emerald-200">
          <span className="h-2 w-2 rounded-full bg-emerald-300 animate-pulse" />
          Gemini validation on
        </div>
      </div>

      <div className="mt-4 rounded-2xl border border-white/10 bg-white/5 p-4 text-sm text-slate-200">
        {data.summary}
      </div>

      <div className="mt-4 grid gap-4 md:grid-cols-3 text-sm">
        <div className="rounded-2xl border border-white/10 bg-slate-900/60 p-4">
          <p className="text-xs uppercase tracking-[0.3em] text-slate-500">Total weight</p>
          <p className="text-3xl font-semibold text-white">{data.total_weight_kg} kg</p>
          <p className="text-xs text-slate-500">within your limit</p>
        </div>
        <div className="rounded-2xl border border-white/10 bg-slate-900/60 p-4">
          <p className="text-xs uppercase tracking-[0.3em] text-slate-500">Must pack</p>
          <p className="text-3xl font-semibold text-white">{data.must_pack.length}</p>
          <p className="text-xs text-slate-500">core items</p>
        </div>
        <div className="rounded-2xl border border-white/10 bg-slate-900/60 p-4">
          <p className="text-xs uppercase tracking-[0.3em] text-slate-500">Optional</p>
          <p className="text-3xl font-semibold text-white">{data.optional.length}</p>
          <p className="text-xs text-slate-500">nice-to-haves</p>
        </div>
      </div>

      <Section title="Must pack" badge={`${data.must_pack.length} items`}>
        <ItemGrid items={data.must_pack} highlight />
      </Section>

      {data.optional.length > 0 && (
        <Section title="Pack if you have headroom" badge={`${data.optional.length} items`}>
          <ItemGrid items={data.optional} />
        </Section>
      )}

      {data.rent_or_buy.length > 0 && (
        <Section title="Rent or buy in-destination" badge={`${data.rent_or_buy.length} items`}>
          <ItemGrid items={data.rent_or_buy} subtle />
        </Section>
      )}
    </div>
  );
}

function Section({
  title,
  badge,
  children,
}: {
  title: string;
  badge: string;
  children: React.ReactNode;
}) {
  return (
    <div className="mt-6">
      <div className="flex items-center justify-between text-sm text-slate-300">
        <p className="font-semibold text-white">{title}</p>
        <span className="rounded-full border border-white/10 px-3 py-0.5 text-xs">{badge}</span>
      </div>
      <div className="mt-3">{children}</div>
    </div>
  );
}

function ItemGrid({
  items,
  highlight = false,
  subtle = false,
}: {
  items: PackingItem[];
  highlight?: boolean;
  subtle?: boolean;
}) {
  const baseStyles = subtle
    ? 'border-white/5 bg-amber-400/5 text-amber-50'
    : highlight
    ? 'border-emerald-400/40 bg-emerald-400/5 text-emerald-50'
    : 'border-white/10 bg-white/5 text-slate-100';

  return (
    <div className="grid gap-3 md:grid-cols-2">
      {items.map((item, idx) => (
        <div key={`${item.item.name}-${idx}`} className={`rounded-2xl border ${baseStyles} p-4`}>
          <div className="flex items-start justify-between">
            <p className="font-semibold">{item.item.name}</p>
            <span className="text-xs text-slate-400">{item.item.weight_kg} kg</span>
          </div>
          <p className="mt-1 text-xs text-slate-400">{item.rationale}</p>
          <div className="mt-2 flex flex-wrap gap-2">
            {item.item.tags.slice(0, 3).map(tag => (
              <span key={tag} className="rounded-full border border-white/10 px-2 py-0.5 text-[10px] uppercase tracking-[0.2em] text-slate-400">
                {tag}
              </span>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}
