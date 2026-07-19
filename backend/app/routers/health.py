import datetime as dt

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import HealthCheck
from app.schemas import HealthOut
from app.services.uptime import compute_uptime_percent

router = APIRouter(prefix="/api", tags=["health"])

_START_TIME = dt.datetime.utcnow()


@router.get("/health", response_model=HealthOut)
def health(db: Session = Depends(get_db)):
    uptime_seconds = (dt.datetime.utcnow() - _START_TIME).total_seconds()
    uptime_percent = compute_uptime_percent(db)
    return HealthOut(status="ok", uptime_seconds=uptime_seconds, uptime_percent_24h=uptime_percent)
