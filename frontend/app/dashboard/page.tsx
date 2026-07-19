"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { getToken } from "@/lib/auth";
import { getSummary, getTimeseries, getTopProducts, getOrders } from "@/lib/api";
import { useLiveOrders } from "@/lib/useLiveOrders";
import type { KpiSummary, TimeseriesPoint, TopProduct, OrderItem } from "@/lib/types";

import Sidebar from "@/components/Sidebar";
import LiveTicker from "@/components/LiveTicker";
import KpiCard from "@/components/KpiCard";
import RevenueChart from "@/components/RevenueChart";
import TopProductsChart from "@/components/TopProductsChart";
import OrdersTable from "@/components/OrdersTable";
import SystemHealthPanel from "@/components/SystemHealthPanel";
import CsvImportPanel from "@/components/CsvImportPanel";

const REFRESH_MS = 8000;
const PAGE_SIZE = 8;

export default function DashboardPage() {
  const router = useRouter();
  const { events, connected } = useLiveOrders();

  const [summary, setSummary] = useState<KpiSummary | null>(null);
  const [timeseries, setTimeseries] = useState<TimeseriesPoint[]>([]);
  const [topProducts, setTopProducts] = useState<TopProduct[]>([]);
  const [orders, setOrders] = useState<OrderItem[]>([]);
  const [page, setPage] = useState(1);
  const [totalOrders, setTotalOrders] = useState(0);
  const [loadError, setLoadError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    try {
      const [s, t, p, o] = await Promise.all([
        getSummary(),
        getTimeseries(6),
        getTopProducts(5),
        getOrders(page, PAGE_SIZE),
      ]);
      setSummary(s);
      setTimeseries(t);
      setTopProducts(p);
      setOrders(o.items);
      setTotalOrders(o.total);
      setLoadError(null);
    } catch {
      setLoadError("Can't reach the API. Make sure the backend is running on the expected port.");
    }
  }, [page]);

  useEffect(() => {
    if (!getToken()) {
      router.replace("/login");
      return;
    }
    refresh();
    const interval = setInterval(refresh, REFRESH_MS);
    return () => clearInterval(interval);
  }, [refresh, router]);

  const totalPages = Math.max(1, Math.ceil(totalOrders / PAGE_SIZE));

  return (
    <div className="flex min-h-screen">
      <Sidebar />

      <div className="flex-1 flex flex-col min-w-0">
        <LiveTicker orders={events} connected={connected} />

        <main className="flex-1 p-4 md:p-6 space-y-6 max-w-[1400px] w-full">
          <div>
            <h1 className="font-display text-xl font-medium">Overview</h1>
            <p className="text-sm text-muted">Live e-commerce metrics, updated automatically.</p>
          </div>

          {loadError && (
            <div role="alert" className="bg-alert/10 border border-alert/40 text-alert text-sm rounded-lg px-4 py-3">
              {loadError}
            </div>
          )}

          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            <KpiCard label="Revenue today" value={summary ? `$${summary.revenue_today.toFixed(2)}` : "—"} accent="amber" />
            <KpiCard label="Orders today" value={summary ? summary.orders_today.toLocaleString() : "—"} />
            <KpiCard
              label="Avg order value"
              value={summary ? `$${summary.avg_order_value.toFixed(2)}` : "—"}
              accent="teal"
            />
            <KpiCard
              label="API uptime (24h)"
              value={summary ? `${summary.uptime_percent_24h}%` : "—"}
              sublabel={summary ? `${summary.avg_latency_ms}ms avg latency` : undefined}
            />
          </div>

          <div className="grid lg:grid-cols-3 gap-4">
            <div className="lg:col-span-2">
              <RevenueChart data={timeseries} />
            </div>
            <SystemHealthPanel summary={summary} />
          </div>

          <div className="grid lg:grid-cols-3 gap-4">
            <div className="lg:col-span-2">
              <OrdersTable orders={orders} page={page} totalPages={totalPages} onPageChange={setPage} />
            </div>
            <TopProductsChart data={topProducts} />
          </div>

          <CsvImportPanel onImported={refresh} />
        </main>
      </div>
    </div>
  );
}
