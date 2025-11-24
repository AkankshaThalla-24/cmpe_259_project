from fastapi import APIRouter
from datetime import date, timedelta
from sqlalchemy import text
from db.session import engine

router = APIRouter()

@router.get("/next-month")
def next_month():
    today = date.today()
    if today.month == 12:
        next_month_str = f"{today.year+1}-01"
    else:
        next_month_str = f"{today.year}-{today.month+1:02d}"
    sql = text("""        SELECT * FROM subscription
        WHERE strftime('%Y-%m', next_renewal) = :nm
    """)
    with engine.connect() as conn:
        rows = conn.execute(sql, {"nm": next_month_str}).mappings().all()
    total = sum([float(r["amount"]) for r in rows]) if rows else 0.0
    return {"month": next_month_str, "subscriptions": rows, "total": round(total, 2)}
