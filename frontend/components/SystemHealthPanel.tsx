import type { KpiSummary } from "@/lib/types";

export default function SystemHealthPanel({ summary }: { summary: KpiSummary | null }) {
  if (!summary) return null;

  const throughputPercent = Math.min(
    100,
    (summary.data_points_today / summary.data_points_target_daily) * 100
  );

  return (
    <div className="bg-panel border border-border rounded-xl p-4">
      <h2 className="text-sm text-muted uppercase tracking-wider mb-3">System health</h2>

      <div className="space-y-3">
        <div>
          <div className="flex justify-between text-xs mb-1">
            <span className="text-muted">API uptime (24h)</span>
            <span className="font-mono text-teal">{summary.uptime_percent_24h}%</span>
          </div>
          <div className="h-1.5 bg-panel-alt rounded-full overflow-hidden">
            <div className="h-full bg-teal rounded-full" style={{ width: `${summary.uptime_percent_24h}%` }} />
          </div>
        </div>

        <div>
          <div className="flex justify-between text-xs mb-1">
            <span className="text-muted">Daily throughput vs. target</span>
            <span className="font-mono text-amber">
              {summary.data_points_today.toLocaleString()} / {summary.data_points_target_daily.toLocaleString()}
            </span>
          </div>
          <div className="h-1.5 bg-panel-alt rounded-full overflow-hidden">
            <div className="h-full bg-amber rounded-full" style={{ width: `${throughputPercent}%` }} />
          </div>
        </div>

        <div className="flex justify-between text-xs pt-1">
          <span className="text-muted">Avg response latency</span>
          <span className="font-mono text-ink">{summary.avg_latency_ms} ms</span>
        </div>
        <div className="flex justify-between text-xs">
          <span className="text-muted">Requests, last 24h</span>
          <span className="font-mono text-ink">{summary.api_requests_today.toLocaleString()}</span>
        </div>
      </div>
    </div>
  );
}
