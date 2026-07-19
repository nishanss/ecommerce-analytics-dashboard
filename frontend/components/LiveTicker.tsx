"use client";

import type { LiveOrderEvent } from "@/lib/types";

function formatCurrency(n: number) {
  return `$${n.toFixed(2)}`;
}

export default function LiveTicker({
  orders,
  connected,
}: {
  orders: LiveOrderEvent["data"][];
  connected: boolean;
}) {
  // Duplicate the list so the CSS scroll loop has no visible seam.
  const display = orders.length > 0 ? [...orders, ...orders] : [];

  return (
    <div
      className="relative overflow-hidden border-b border-border bg-panel h-10 flex items-center"
      role="status"
      aria-label="Live order feed"
    >
      <div className="flex items-center gap-2 px-4 shrink-0 border-r border-border h-full">
        <span
          className={`w-1.5 h-1.5 rounded-full ${connected ? "bg-teal animate-pulse-dot" : "bg-muted"}`}
          aria-hidden="true"
        />
        <span className="text-xs font-mono text-muted uppercase tracking-wider">
          {connected ? "Live" : "Connecting…"}
        </span>
      </div>

      {display.length === 0 ? (
        <span className="text-xs text-muted px-4 font-mono">Waiting for the first order…</span>
      ) : (
        <div className="flex animate-ticker whitespace-nowrap" style={{ willChange: "transform" }}>
          {display.map((o, i) => (
            <span key={`${o.id}-${i}`} className="flex items-center gap-2 px-4 font-mono text-xs shrink-0">
              <span className="text-teal">{o.region}</span>
              <span className="text-ink/90">{o.product_title}</span>
              <span className="text-amber">{formatCurrency(o.total)}</span>
              <span className="text-muted">×{o.quantity}</span>
            </span>
          ))}
        </div>
      )}
    </div>
  );
}
