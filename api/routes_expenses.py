from fastapi import APIRouter, Query
from datetime import date
from sqlalchemy import text
from db.session import engine

router = APIRouter()

@router.get("/monthly")
def monthly(month: str | None = None):
    # month: YYYY-MM; default to current
    today = date.today()
    month = month or today.strftime("%Y-%m")
    start = f"{month}-01"
    # naive end: add ~31 days window (you can refine this later)
    end = f"{month}-31"

    sql = text("""
        SELECT category, ROUND(SUM(-amount), 2) AS total
        FROM "transaction"
        WHERE date BETWEEN :start AND :end AND amount < 0
        GROUP BY category
        ORDER BY total DESC12qq
    """)

    # execute safely within a connection context
    with engine.connect() as conn:
        rows = conn.execute(sql, {"start": start, "end": end}).mappings().all()

    return {"month": month, "categories": rows}
