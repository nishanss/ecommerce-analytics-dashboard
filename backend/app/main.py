import asyncio
import logging
import time

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.config import get_settings
from app.database import Base, SessionLocal, engine
from app.models import RequestLog, User
from app.rate_limit import limiter
from app.routers import auth, health, imports, live, metrics, orders, products
from app.security import hash_password
from app.services.simulator import run_simulator
from app.services.third_party import sync_product_catalog
from app.services.uptime import run_uptime_monitor

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("pulseboard")
settings = get_settings()

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name, version="1.0.0")

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = (time.perf_counter() - start) * 1000

    db = SessionLocal()
    try:
        db.add(
            RequestLog(
                path=request.url.path,
                method=request.method,
                status_code=response.status_code,
                duration_ms=duration_ms,
            )
        )
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("failed to log request")
    finally:
        db.close()

    return response


def _seed_demo_user() -> None:
    db = SessionLocal()
    try:
        if not db.query(User).filter(User.username == settings.demo_username).first():
            db.add(User(username=settings.demo_username, hashed_password=hash_password(settings.demo_password)))
            db.commit()
            logger.info("seeded demo user '%s'", settings.demo_username)
    finally:
        db.close()


@app.on_event("startup")
async def on_startup() -> None:
    _seed_demo_user()

    db = SessionLocal()
    try:
        await sync_product_catalog(db)
    finally:
        db.close()

    asyncio.create_task(run_simulator())
    asyncio.create_task(run_uptime_monitor())
    logger.info("PulseBoard API ready")


app.include_router(auth.router)
app.include_router(health.router)
app.include_router(metrics.router)
app.include_router(orders.router)
app.include_router(products.router)
app.include_router(imports.router)
app.include_router(live.router)


@app.get("/")
def root():
    return {"service": settings.app_name, "status": "running"}
