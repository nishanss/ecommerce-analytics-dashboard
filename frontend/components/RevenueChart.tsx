"use client";

import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Tooltip,
  Filler,
} from "chart.js";
import { Line } from "react-chartjs-2";
import type { TimeseriesPoint } from "@/lib/types";

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Tooltip, Filler);

export default function RevenueChart({ data }: { data: TimeseriesPoint[] }) {
  const chartData = {
    labels: data.map((d) => d.bucket),
    datasets: [
      {
        label: "Revenue",
        data: data.map((d) => d.revenue),
        borderColor: "#F0A94E",
        backgroundColor: "rgba(240, 169, 78, 0.12)",
        pointRadius: 0,
        pointHoverRadius: 4,
        tension: 0.35,
        fill: true,
        borderWidth: 2,
      },
    ],
  };

  return (
    <div className="bg-panel border border-border rounded-xl p-4 h-72 flex flex-col">
      <h2 className="text-sm text-muted uppercase tracking-wider mb-3">Revenue, last few hours</h2>
      <div className="flex-1 min-h-0">
        {data.length === 0 ? (
          <div className="h-full flex items-center justify-center text-sm text-muted">
            No orders yet — leave the simulator running and this fills in live.
          </div>
        ) : (
          <Line
            data={chartData}
            options={{
              responsive: true,
              maintainAspectRatio: false,
              plugins: { legend: { display: false } },
              scales: {
                x: {
                  ticks: { color: "#8792A2", font: { family: "JetBrains Mono, ui-monospace, monospace", size: 10 } },
                  grid: { color: "#232D38" },
                },
                y: {
                  ticks: { color: "#8792A2", font: { family: "JetBrains Mono, ui-monospace, monospace", size: 10 } },
                  grid: { color: "#232D38" },
                },
              },
            }}
          />
        )}
      </div>
    </div>
  );
}
