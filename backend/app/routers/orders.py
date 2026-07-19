from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Order
from app.schemas import OrderPage
from app.security import get_current_username

router = APIRouter(prefix="/api/orders", tags=["orders"])


@router.get("", response_model=OrderPage)
def list_orders(
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
    region: str | None = None,
    source: str | None = None,
    db: Session = Depends(get_db),
    _user: str = Depends(get_current_username),
):
    query = db.query(Order)
    if region:
        query = query.filter(Order.region == region)
    if source:
        query = query.filter(Order.source == source)

    total = query.count()
    items = (
        query.order_by(Order.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return OrderPage(items=items, total=total, page=page, page_size=page_size)
