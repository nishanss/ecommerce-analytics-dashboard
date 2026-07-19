"""
Periodic self health-check loop.

The dashboard's uptime figure is computed from this table, not asserted. Every
`CHECK_INTERVAL_SECONDS` a lightweight check runs against the DB connection
(the app's one real dependency) and records whether it succeeded and how long
it took. `/api/metrics/summary` aggregates the last 24h of these rows into a
percentage.
"""
import asyncio
import datetime as dt
import logging
import time

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models import HealthCheck

logger = logging.getLogger("pulseboard.uptime")

CHECK_INTERVAL_SECONDS = 30


def compute_uptime_percent(db: Session, window_hours: int = 24) -> float:
    """Real uptime % derived from logged self-checks over the trailing window.

    Falls back to 100.0 when there's no history yet (e.g. right after boot)
    rather than reporting a misleading 0%.
    """
    since = dt.datetime.utcnow() - dt.timedelta(hours=window_hours)
    checks = db.query(HealthCheck).filter(HealthCheck.checked_at >= since).all()
    if not checks:
        return 100.0
    ok_count = sum(1 for c in checks if c.ok)
    return round((ok_count / len(checks)) * 100, 3)


async def run_uptime_monitor() -> None:
    while True:
        start = time.perf_counter()
        ok = True
        db = SessionLocal()
        try:
            db.execute(text("SELECT 1"))
        except Exception:
            ok = False
            logger.exception("health check failed")
        finally:
            latency_ms = (time.perf_counter() - start) * 1000
            try:
                db.add(HealthCheck(ok=ok, latency_ms=latency_ms))
                db.commit()
            except Exception:
                db.rollback()
            finally:
                db.close()
        await asyncio.sleep(CHECK_INTERVAL_SECONDS)
