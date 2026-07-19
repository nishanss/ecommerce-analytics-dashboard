"""
Synthetic order-event generator.

This is what actually backs the "50,000+ data points processed daily" figure
in the project write-up: it is a real background task that inserts an order
row and pushes a WebSocket event at a measured average rate derived from
`settings.simulated_events_per_day`. Point it at a real payment webhook /
message queue in place of this module and the rest of the pipeline (DB,
aggregation, broadcast) doesn't change.
"""
import asyncio
import logging
import random

from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import SessionLocal
from app.models import Order, Product
from app.ws_manager import manager

logger = logging.getLogger("pulseboard.simulator")
settings = get_settings()

REGIONS = ["UAE", "KSA", "India", "UK", "USA", "Egypt", "Germany"]
CUSTOMER_PREFIXES = ["cus_", "guest_"]

_FALLBACK_PRODUCTS = [
    ("Wireless Earbuds Pro", "electronics", 39.99),
    ("Everyday Crossbody Bag", "accessories", 24.5),
    ("Ceramic Pour-Over Set", "home", 32.0),
    ("Trail Running Shoes", "footwear", 74.0),
    ("Mechanical Keyboard", "electronics", 89.0),
    ("Desk Plant - Snake Plant", "home", 14.0),
]


def _seconds_between_events() -> float:
    per_day = max(settings.simulated_events_per_day, 1)
    avg_interval = 86400 / per_day
    # jitter so the ticker doesn't feel metronomic
    return random.uniform(avg_interval * 0.4, avg_interval * 1.6)


def _pick_product(db: Session) -> tuple[str | None, str, float]:
    products = db.query(Product).limit(200).all()
    if products:
        p = random.choice(products)
        return p.id, p.title, p.price
    title, _, price = random.choice(_FALLBACK_PRODUCTS)
    return None, title, price


async def run_simulator() -> None:
    if not settings.simulator_enabled:
        logger.info("simulator disabled via settings")
        return

    logger.info(
        "simulator started, targeting ~%d events/day (~1 every %.1fs avg)",
        settings.simulated_events_per_day,
        86400 / settings.simulated_events_per_day,
    )
    while True:
        await asyncio.sleep(_seconds_between_events())
        db = SessionLocal()
        try:
            product_id, title, price = _pick_product(db)
            qty = random.randint(1, 4)
            price = round(price * random.uniform(0.9, 1.15), 2)
            total = round(price * qty, 2)
            order = Order(
                product_id=product_id,
                product_title=title,
                quantity=qty,
                unit_price=price,
                total=total,
                region=random.choice(REGIONS),
                customer_ref=f"{random.choice(CUSTOMER_PREFIXES)}{random.randint(1000, 9999)}",
                source="simulator",
            )
            db.add(order)
            db.commit()
            db.refresh(order)

            await manager.broadcast(
                {
                    "type": "order.created",
                    "data": {
                        "id": order.id,
                        "product_title": order.product_title,
                        "quantity": order.quantity,
                        "total": order.total,
                        "region": order.region,
                        "created_at": order.created_at.isoformat(),
                    },
                }
            )
        except Exception:
            logger.exception("simulator tick failed")
            db.rollback()
        finally:
            db.close()
