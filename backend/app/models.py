import datetime as dt
import uuid

from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String

from app.database import Base


def _uuid() -> str:
    return uuid.uuid4().hex


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=_uuid)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime, default=dt.datetime.utcnow)


class Product(Base):
    __tablename__ = "products"

    id = Column(String, primary_key=True, default=_uuid)
    external_id = Column(String, index=True, nullable=True)  # id from the third-party catalog, if any
    title = Column(String, nullable=False)
    category = Column(String, index=True, nullable=False, default="general")
    price = Column(Float, nullable=False, default=0.0)
    source = Column(String, nullable=False, default="internal")  # "internal" | "third_party" | "csv_import"
    created_at = Column(DateTime, default=dt.datetime.utcnow)


class Order(Base):
    __tablename__ = "orders"

    id = Column(String, primary_key=True, default=_uuid)
    product_id = Column(String, index=True, nullable=True)
    product_title = Column(String, nullable=False)
    quantity = Column(Integer, nullable=False, default=1)
    unit_price = Column(Float, nullable=False, default=0.0)
    total = Column(Float, nullable=False, default=0.0)
    region = Column(String, index=True, nullable=False, default="unknown")
    customer_ref = Column(String, nullable=False, default="guest")
    source = Column(String, nullable=False, default="simulator")  # "simulator" | "csv_import"
    created_at = Column(DateTime, default=dt.datetime.utcnow, index=True)


class ImportLog(Base):
    __tablename__ = "import_logs"

    id = Column(String, primary_key=True, default=_uuid)
    filename = Column(String, nullable=False)
    rows_received = Column(Integer, nullable=False, default=0)
    rows_imported = Column(Integer, nullable=False, default=0)
    rows_rejected = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, default=dt.datetime.utcnow)


class HealthCheck(Base):
    """
    Rolling log of internal self-checks. This is what the uptime percentage
    on the dashboard is actually computed from -- it's a real number derived
    from real checks, not a static claim.
    """

    __tablename__ = "health_checks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ok = Column(Boolean, nullable=False, default=True)
    latency_ms = Column(Float, nullable=False, default=0.0)
    checked_at = Column(DateTime, default=dt.datetime.utcnow, index=True)


class RequestLog(Base):
    """
    One row per API request, used to compute the daily request volume shown
    on the dashboard and referenced in the project write-up.
    """

    __tablename__ = "request_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    path = Column(String, nullable=False)
    method = Column(String, nullable=False)
    status_code = Column(Integer, nullable=False)
    duration_ms = Column(Float, nullable=False, default=0.0)
    created_at = Column(DateTime, default=dt.datetime.utcnow, index=True)
