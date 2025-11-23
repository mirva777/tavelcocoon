import type { TripDay } from '../../types/index';

interface Props {
  data: {
    segments: Array<{
      city: string;
      arrival: string;
      departure: string;
      climate_summary: string;
    }>;
    climate_shocks?: Array<{
      from_city: string;
      to_city: string;
      temp_delta: number;
      severity: string;
    }>;
  };
  dailyClimate: TripDay[];
}

export default function TripOverviewCard({ data, dailyClimate }: Props) {
  const getSegmentStats = (segmentIndex: number) => {
    const segment = data.segments[segmentIndex];
    const segmentDays = dailyClimate.filter(day => day.city === segment.city);
    if (segmentDays.length === 0) return null;
    const avgTemp = segmentDays.reduce((sum, day) => sum + (day.temp_max + day.temp_min) / 2, 0) / segmentDays.length;
    const avgUV = segmentDays.reduce((sum, day) => sum + day.uv_index, 0) / segmentDays.length;
    const avgHumidity = segmentDays.reduce((sum, day) => sum + day.humidity, 0) / segmentDays.length;
    const maxRainProb = Math.max(...segmentDays.map(day => day.rain_prob));
    return {
      avgTemp: Math.round(avgTemp),
      tempRange: `${Math.round(Math.min(...segmentDays.map(d => d.temp_min)))}°-${Math.round(Math.max(...segmentDays.map(d => d.temp_max)))}°C`,
      avgUV: avgUV.toFixed(1),
      avgHumidity: Math.round(avgHumidity),
      maxRainProb: Math.round(maxRainProb * 100)
    };
  };

  return (
    <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="text-xs uppercase tracking-[0.4em] text-slate-500">Telemetry</p>
          <h3 className="text-2xl font-semibold text-white">Trip overview</h3>
        </div>
        <div className="rounded-full border border-white/10 px-4 py-1 text-xs text-slate-300">
          {data.segments.length} segments synced
        </div>
      </div>
      <div className="mt-6 space-y-4">
        {data.segments.map((seg, idx) => {
          const stats = getSegmentStats(idx);
          return (
            <div key={idx} className="rounded-2xl border border-white/10 bg-slate-900/60 p-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <p className="text-sm text-slate-400">Stop {idx + 1}</p>
                  <p className="text-xl font-semibold text-white">{seg.city}</p>
                  <p className="text-xs text-slate-500">
                    {new Date(seg.arrival).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })} →
                    {new Date(seg.departure).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
                  </p>
                </div>
                <span className="rounded-full border border-white/10 px-3 py-1 text-xs uppercase tracking-[0.3em] text-slate-400">
                  {seg.climate_summary.replace('_', ' ')}
                </span>
              </div>
              {stats && (
                <div className="mt-4 grid gap-3 md:grid-cols-4 text-sm text-slate-300">
                  <div className="rounded-2xl border border-white/5 bg-white/5 p-3">
                    <p className="text-xs uppercase tracking-[0.3em] text-slate-500">Temp avg</p>
                    <p className="text-xl font-semibold text-white">{stats.avgTemp}°C</p>
                    <p className="text-xs text-slate-500">{stats.tempRange}</p>
                  </div>
                  <div className="rounded-2xl border border-white/5 bg-white/5 p-3">
                    <p className="text-xs uppercase tracking-[0.3em] text-slate-500">UV</p>
                    <p className="text-xl font-semibold text-white">{stats.avgUV}</p>
                    <p className="text-xs text-slate-500">
                      {parseFloat(stats.avgUV) < 3 ? 'Low' : parseFloat(stats.avgUV) < 6 ? 'Moderate' : parseFloat(stats.avgUV) < 8 ? 'High' : 'Extreme'}
                    </p>
                  </div>
                  <div className="rounded-2xl border border-white/5 bg-white/5 p-3">
                    <p className="text-xs uppercase tracking-[0.3em] text-slate-500">Humidity</p>
                    <p className="text-xl font-semibold text-white">{stats.avgHumidity}%</p>
                    <p className="text-xs text-slate-500">
                      {stats.avgHumidity < 30 ? 'Dry' : stats.avgHumidity < 60 ? 'Comfortable' : 'Humid'}
                    </p>
                  </div>
                  <div className="rounded-2xl border border-white/5 bg-white/5 p-3">
                    <p className="text-xs uppercase tracking-[0.3em] text-slate-500">Rain risk</p>
                    <p className="text-xl font-semibold text-white">{stats.maxRainProb}%</p>
                    <p className="text-xs text-slate-500">
                      {stats.maxRainProb < 30 ? 'Unlikely' : stats.maxRainProb < 60 ? 'Possible' : 'Likely'}
                    </p>
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>

      {data.climate_shocks && data.climate_shocks.length > 0 && (
        <div className="mt-6 rounded-2xl border border-amber-400/30 bg-amber-400/10 p-4 text-sm text-amber-100">
          <p className="text-xs uppercase tracking-[0.3em]">Climate shocks detected</p>
          <div className="mt-3 space-y-2">
            {data.climate_shocks.map((shock, idx) => (
              <div key={idx} className="flex items-center justify-between gap-2 rounded-xl border border-white/10 bg-white/10 p-3">
                <span className="font-semibold">{shock.from_city} → {shock.to_city}</span>
                <span>{Math.abs(shock.temp_delta)}°C delta · {shock.severity}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
