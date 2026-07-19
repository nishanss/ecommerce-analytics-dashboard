import datetime as dt

from pydantic import BaseModel, Field


# --- Auth ---
class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in_minutes: int


# --- Orders ---
class OrderOut(BaseModel):
    id: str
    product_title: str
    quantity: int
    unit_price: float
    total: float
    region: str
    customer_ref: str
    source: str
    created_at: dt.datetime

    model_config = {"from_attributes": True}


class OrderPage(BaseModel):
    items: list[OrderOut]
    total: int
    page: int
    page_size: int


# --- Products ---
class ProductOut(BaseModel):
    id: str
    title: str
    category: str
    price: float
    source: str

    model_config = {"from_attributes": True}


# --- Metrics ---
class KpiSummary(BaseModel):
    revenue_today: float
    orders_today: int
    data_points_today: int
    data_points_target_daily: int
    avg_order_value: float
    api_requests_today: int
    uptime_percent_24h: float
    avg_latency_ms: float


class TimeseriesPoint(BaseModel):
    bucket: str
    revenue: float
    orders: int


class TopProduct(BaseModel):
    product_title: str
    units_sold: int
    revenue: float


# --- Imports ---
class ImportResult(BaseModel):
    filename: str
    rows_received: int
    rows_imported: int
    rows_rejected: int
    message: str


# --- Health ---
class HealthOut(BaseModel):
    status: str
    uptime_seconds: float
    uptime_percent_24h: float
