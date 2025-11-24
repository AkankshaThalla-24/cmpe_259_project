from fastapi import APIRouter, Query
from datetime import date, timedelta
from sqlalchemy import text
from db.session import engine

router = APIRouter()

@router.get("/next")
def next_bill():
    sql = text("""        SELECT * FROM bill
        WHERE due_date >= :today
        ORDER BY due_date ASC
        LIMIT 1
    """)
    with engine.connect() as conn:
        row = conn.execute(sql, {"today": date.today()}).mappings().first()
    return {"next_bill": row}

@router.get("/due")
def due(days: int = 14):
    sql = text("""        SELECT * FROM bill
        WHERE due_date BETWEEN :start AND :end
        ORDER BY due_date ASC
    """)
    start = date.today()
    end = start + timedelta(days=days)
    with engine.connect() as conn:
        rows = conn.execute(sql, {"start": start, "end": end}).mappings().all()
    return {"window_days": days, "bills": rows}
