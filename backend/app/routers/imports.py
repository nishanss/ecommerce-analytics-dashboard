from fastapi import APIRouter, Depends, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import ImportResult
from app.security import get_current_username
from app.services.csv_importer import import_orders_csv

router = APIRouter(prefix="/api/imports", tags=["imports"])


@router.post("/csv", response_model=ImportResult)
async def import_csv(
    file: UploadFile,
    db: Session = Depends(get_db),
    _user: str = Depends(get_current_username),
):
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only .csv files are accepted")

    raw = await file.read()
    try:
        log = import_orders_csv(db, file.filename, raw)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return ImportResult(
        filename=log.filename,
        rows_received=log.rows_received,
        rows_imported=log.rows_imported,
        rows_rejected=log.rows_rejected,
        message=f"Imported {log.rows_imported} of {log.rows_received} rows.",
    )
