import { getToken, clearToken } from "./auth";
import type { KpiSummary, OrderPage, TimeseriesPoint, TopProduct } from "./types";

export const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
export const WS_BASE = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000";

class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = {
    ...(options.headers as Record<string, string>),
  };
  if (token) headers["Authorization"] = `Bearer ${token}`;
  if (!(options.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
  }

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });

  if (res.status === 401) {
    clearToken();
    if (typeof window !== "undefined") window.location.href = "/login";
    throw new ApiError(401, "Session expired");
  }

  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: res.statusText }));
    throw new ApiError(res.status, body.detail || "Request failed");
  }

  return res.json();
}

export async function login(username: string, password: string) {
  return request<{ access_token: string; expires_in_minutes: number }>("/api/auth/login", {
    method: "POST",
    body: JSON.stringify({ username, password }),
  });
}

export const getSummary = () => request<KpiSummary>("/api/metrics/summary");

export const getTimeseries = (hours = 6) => request<TimeseriesPoint[]>(`/api/metrics/timeseries?hours=${hours}`);

export const getTopProducts = (limit = 5) => request<TopProduct[]>(`/api/metrics/top-products?limit=${limit}`);

export const getOrders = (page = 1, pageSize = 10) =>
  request<OrderPage>(`/api/orders?page=${page}&page_size=${pageSize}`);

export async function uploadOrdersCsv(file: File) {
  const form = new FormData();
  form.append("file", file);
  return request<{ filename: string; rows_received: number; rows_imported: number; rows_rejected: number; message: string }>(
    "/api/imports/csv",
    { method: "POST", body: form }
  );
}

export { ApiError };
