"use client";

import type { OrderItem } from "@/lib/types";

function formatTime(iso: string) {
  return new Date(iso).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });
}

const SOURCE_LABEL: Record<string, string> = {
  simulator: "Live",
  csv_import: "CSV",
};

export default function OrdersTable({
  orders,
  page,
  totalPages,
  onPageChange,
}: {
  orders: OrderItem[];
  page: number;
  totalPages: number;
  onPageChange: (page: number) => void;
}) {
  return (
    <div className="bg-panel border border-border rounded-xl p-4">
      <div className="flex items-center justify-between mb-3">
        <h2 className="text-sm text-muted uppercase tracking-wider">Recent orders</h2>
        <div className="flex items-center gap-2 text-xs text-muted">
          <button
            onClick={() => onPageChange(Math.max(1, page - 1))}
            disabled={page <= 1}
            className="px-2 py-1 rounded border border-border hover:bg-panel-alt disabled:opacity-40 disabled:hover:bg-transparent transition-colors"
            aria-label="Previous page"
          >
            ←
          </button>
          <span className="tabular-nums">
            Page {page} of {Math.max(totalPages, 1)}
          </span>
          <button
            onClick={() => onPageChange(Math.min(totalPages, page + 1))}
            disabled={page >= totalPages}
            className="px-2 py-1 rounded border border-border hover:bg-panel-alt disabled:opacity-40 disabled:hover:bg-transparent transition-colors"
            aria-label="Next page"
          >
            →
          </button>
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <caption className="sr-only">Recent orders</caption>
          <thead>
            <tr className="text-left text-xs text-muted uppercase tracking-wider border-b border-border">
              <th scope="col" className="py-2 pr-4 font-medium">
                Time
              </th>
              <th scope="col" className="py-2 pr-4 font-medium">
                Product
              </th>
              <th scope="col" className="py-2 pr-4 font-medium">
                Region
              </th>
              <th scope="col" className="py-2 pr-4 font-medium">
                Source
              </th>
              <th scope="col" className="py-2 pr-0 font-medium text-right">
                Total
              </th>
            </tr>
          </thead>
          <tbody>
            {orders.length === 0 ? (
              <tr>
                <td colSpan={5} className="py-6 text-center text-muted text-sm">
                  No orders in this range yet.
                </td>
              </tr>
            ) : (
              orders.map((o) => (
                <tr key={o.id} className="border-b border-border/60 last:border-0">
                  <td className="py-2 pr-4 font-mono text-xs text-muted whitespace-nowrap">
                    {formatTime(o.created_at)}
                  </td>
                  <td className="py-2 pr-4">{o.product_title}</td>
                  <td className="py-2 pr-4 text-muted">{o.region}</td>
                  <td className="py-2 pr-4">
                    <span
                      className={`text-xs px-1.5 py-0.5 rounded border ${
                        o.source === "simulator"
                          ? "border-teal/40 text-teal"
                          : "border-amber/40 text-amber"
                      }`}
                    >
                      {SOURCE_LABEL[o.source] ?? o.source}
                    </span>
                  </td>
                  <td className="py-2 pr-0 text-right font-mono tabular-nums">${o.total.toFixed(2)}</td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
