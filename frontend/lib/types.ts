export interface KpiSummary {
  revenue_today: number;
  orders_today: number;
  data_points_today: number;
  data_points_target_daily: number;
  avg_order_value: number;
  api_requests_today: number;
  uptime_percent_24h: number;
  avg_latency_ms: number;
}

export interface TimeseriesPoint {
  bucket: string;
  revenue: number;
  orders: number;
}

export interface TopProduct {
  product_title: string;
  units_sold: number;
  revenue: number;
}

export interface OrderItem {
  id: string;
  product_title: string;
  quantity: number;
  unit_price: number;
  total: number;
  region: string;
  customer_ref: string;
  source: string;
  created_at: string;
}

export interface OrderPage {
  items: OrderItem[];
  total: number;
  page: number;
  page_size: number;
}

export interface LiveOrderEvent {
  type: "order.created";
  data: {
    id: string;
    product_title: string;
    quantity: number;
    total: number;
    region: string;
    created_at: string;
  };
}
