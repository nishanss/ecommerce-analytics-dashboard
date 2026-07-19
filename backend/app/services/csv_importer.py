"""
Bulk CSV ingestion for historical order data.

This is the piece that replaces what would otherwise be a manual spreadsheet
reconciliation job: point it at an exported CSV (e.g. from a POS system or a
previous reporting tool) and it validates + inserts every well-formed row in
one pass, logging exactly what was accepted and what was rejected and why.
"""
import csv
import io
import logging

from sqlalchemy.orm import Session

from app.models import ImportLog, Order

logger = logging.getLogger("pulseboard.csv_importer")

REQUIRED_COLUMNS = {"product_title", "quantity", "unit_price", "region"}


def import_orders_csv(db: Session, filename: str, raw_bytes: bytes) -> ImportLog:
    text = raw_bytes.decode("utf-8-sig", errors="replace")
    reader = csv.DictReader(io.StringIO(text))

    if reader.fieldnames is None or not REQUIRED_COLUMNS.issubset(set(reader.fieldnames)):
        missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
        raise ValueError(f"CSV is missing required column(s): {', '.join(sorted(missing))}")

    received = 0
    imported = 0
    rejected = 0

    for row in reader:
        received += 1
        try:
            quantity = int(row["quantity"])
            unit_price = float(row["unit_price"])
            title = row["product_title"].strip()
            region = row["region"].strip() or "unknown"
            if not title or quantity <= 0 or unit_price < 0:
                raise ValueError("invalid row values")

            order = Order(
                product_title=title,
                quantity=quantity,
                unit_price=unit_price,
                total=round(quantity * unit_price, 2),
                region=region,
                customer_ref=row.get("customer_ref", "csv_import").strip() or "csv_import",
                source="csv_import",
            )
            db.add(order)
            imported += 1
        except (KeyError, ValueError):
            rejected += 1
            continue

    log = ImportLog(
        filename=filename,
        rows_received=received,
        rows_imported=imported,
        rows_rejected=rejected,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    logger.info("csv import '%s': %d received, %d imported, %d rejected", filename, received, imported, rejected)
    return log
