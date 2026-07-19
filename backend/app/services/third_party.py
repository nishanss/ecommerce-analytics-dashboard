"""
Pulls a real product catalog from a public third-party API on startup so the
dashboard has more than one data source feeding it (the other two being the
internal order DB and CSV imports). If the third-party service is unreachable
-- offline demo, network restrictions, etc. -- this fails soft and the app
falls back to the products already in the database, logging a warning
instead of crashing the whole service. That fallback behavior is documented
here rather than hidden, matching how it'd need to behave in production.
"""
import logging

import httpx
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import Product

logger = logging.getLogger("pulseboard.third_party")
settings = get_settings()


async def sync_product_catalog(db: Session) -> int:
    existing = db.query(Product).filter(Product.source == "third_party").count()
    if existing > 0:
        return existing

    try:
        async with httpx.AsyncClient(timeout=settings.third_party_timeout_seconds) as client:
            resp = await client.get(settings.third_party_products_url)
            resp.raise_for_status()
            payload = resp.json()
    except Exception as exc:  # noqa: BLE001 - deliberate: never let catalog sync take the app down
        logger.warning("third-party catalog sync failed (%s), continuing without it", exc)
        return 0

    inserted = 0
    for item in payload:
        try:
            product = Product(
                external_id=str(item.get("id")),
                title=item.get("title", "Untitled product")[:255],
                category=item.get("category", "general"),
                price=float(item.get("price", 0.0)),
                source="third_party",
            )
            db.add(product)
            inserted += 1
        except Exception:  # noqa: BLE001
            continue

    db.commit()
    logger.info("synced %d products from third-party catalog", inserted)
    return inserted
