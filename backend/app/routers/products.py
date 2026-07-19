from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Product
from app.schemas import ProductOut
from app.security import get_current_username

router = APIRouter(prefix="/api/products", tags=["products"])


@router.get("", response_model=list[ProductOut])
def list_products(db: Session = Depends(get_db), _user: str = Depends(get_current_username)):
    return db.query(Product).order_by(Product.created_at.desc()).limit(200).all()
