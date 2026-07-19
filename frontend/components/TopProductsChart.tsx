"use client";

import { Chart as ChartJS, CategoryScale, LinearScale, BarElement, Tooltip } from "chart.js";
import { Bar } from "react-chartjs-2";
import type { TopProduct } from "@/lib/types";

ChartJS.register(CategoryScale, LinearScale, BarElement, Tooltip);

export default function TopProductsChart({ data }: { data: TopProduct[] }) {
  const chartData = {
    labels: data.map((d) => d.product_title),
    datasets: [
      {
        label: "Revenue",
        data: data.map((d) => d.revenue),
        backgroundColor: "#3FB6A8",
        borderRadius: 4,
        maxBarThickness: 28,
      },
    ],
  };

  return (
    <div className="bg-panel border border-border rounded-xl p-4 h-72 flex flex-col">
      <h2 className="text-sm text-muted uppercase tracking-wider mb-3">Top products by revenue</h2>
      <div className="flex-1 min-h-0">
        {data.length === 0 ? (
          <div className="h-full flex items-center justify-center text-sm text-muted">Not enough data yet.</div>
        ) : (
          <Bar
            data={chartData}
            options={{
              indexAxis: "y" as const,
              responsive: true,
              maintainAspectRatio: false,
              plugins: { legend: { display: false } },
              scales: {
                x: {
                  ticks: { color: "#8792A2", font: { family: "JetBrains Mono, ui-monospace, monospace", size: 10 } },
                  grid: { color: "#232D38" },
                },
                y: {
                  ticks: { color: "#8792A2", font: { size: 11 } },
                  grid: { display: false },
                },
              },
            }}
          />
        )}
      </div>
    </div>
  );
}
