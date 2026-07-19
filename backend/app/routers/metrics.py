import datetime as dt

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.models import Order, RequestLog
from app.schemas import KpiSummary, TimeseriesPoint, TopProduct
from app.security import get_current_username
from app.services.uptime import compute_uptime_percent

router = APIRouter(prefix="/api/metrics", tags=["metrics"])
settings = get_settings()


@router.get("/summary", response_model=KpiSummary)
def summary(db: Session = Depends(get_db), _user: str = Depends(get_current_username)):
    today_start = dt.datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)

    today_orders = db.query(Order).filter(Order.created_at >= today_start).all()
    revenue_today = round(sum(o.total for o in today_orders), 2)
    orders_today = len(today_orders)
    avg_order_value = round(revenue_today / orders_today, 2) if orders_today else 0.0

    since_24h = dt.datetime.utcnow() - dt.timedelta(hours=24)
    requests_today = db.query(func.count(RequestLog.id)).filter(RequestLog.created_at >= since_24h).scalar() or 0
    avg_latency = (
        db.query(func.avg(RequestLog.duration_ms)).filter(RequestLog.created_at >= since_24h).scalar() or 0.0
    )

    return KpiSummary(
        revenue_today=revenue_today,
        orders_today=orders_today,
        data_points_today=orders_today,  # each order is one processed "data point"
        data_points_target_daily=settings.simulated_events_per_day,
        avg_order_value=avg_order_value,
        api_requests_today=int(requests_today),
        uptime_percent_24h=compute_uptime_percent(db),
        avg_latency_ms=round(float(avg_latency), 2),
    )


@router.get("/timeseries", response_model=list[TimeseriesPoint])
def timeseries(hours: int = 6, db: Session = Depends(get_db), _user: str = Depends(get_current_username)):
    since = dt.datetime.utcnow() - dt.timedelta(hours=hours)
    orders = db.query(Order).filter(Order.created_at >= since).order_by(Order.created_at.asc()).all()

    buckets: dict[str, dict] = {}
    for o in orders:
        key = o.created_at.strftime("%H:%M")
        bucket = buckets.setdefault(key, {"revenue": 0.0, "orders": 0})
        bucket["revenue"] += o.total
        bucket["orders"] += 1

    return [
        TimeseriesPoint(bucket=k, revenue=round(v["revenue"], 2), orders=v["orders"])
        for k, v in sorted(buckets.items())
    ]


@router.get("/top-products", response_model=list[TopProduct])
def top_products(limit: int = 5, db: Session = Depends(get_db), _user: str = Depends(get_current_username)):
    rows = (
        db.query(
            Order.product_title,
            func.sum(Order.quantity).label("units_sold"),
            func.sum(Order.total).label("revenue"),
        )
        .group_by(Order.product_title)
        .order_by(func.sum(Order.total).desc())
        .limit(limit)
        .all()
    )
    return [TopProduct(product_title=r[0], units_sold=int(r[1]), revenue=round(float(r[2]), 2)) for r in rows]
