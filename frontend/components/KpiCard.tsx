export default function KpiCard({
  label,
  value,
  sublabel,
  accent = "ink",
}: {
  label: string;
  value: string;
  sublabel?: string;
  accent?: "ink" | "amber" | "teal" | "alert";
}) {
  const accentClass = {
    ink: "text-ink",
    amber: "text-amber",
    teal: "text-teal",
    alert: "text-alert",
  }[accent];

  return (
    <div className="bg-panel border border-border rounded-xl p-4 flex flex-col gap-1">
      <span className="text-xs text-muted uppercase tracking-wider">{label}</span>
      <span className={`font-display text-2xl font-medium tabular-nums ${accentClass}`}>{value}</span>
      {sublabel && <span className="text-xs text-muted">{sublabel}</span>}
    </div>
  );
}
