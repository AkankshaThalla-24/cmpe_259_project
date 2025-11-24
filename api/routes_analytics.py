from fastapi import APIRouter
from datetime import date, timedelta
from sqlalchemy import text
from db.session import engine

router = APIRouter()

@router.get("/unusual")
def unusual(min_amount: float = 200.0, window_days: int = 30):
    start = date.today() - timedelta(days=window_days)
    sql = text("""        SELECT * FROM transaction
        WHERE amount < 0 AND date >= :start AND -amount >= :min_amount
        ORDER BY date DESC
    """)
    with engine.connect() as conn:
        rows = conn.execute(sql, {"start": start, "min_amount": min_amount}).mappings().all()
    return {"window_days": window_days, "min_amount": min_amount, "transactions": rows}

@router.get("/merchant/top")
def top_merchant(month: str | None = None):
    today = date.today()
    month = month or today.strftime("%Y-%m")
    sql = text("""        SELECT merchant, ROUND(SUM(-amount),2) AS total
        FROM transaction
        WHERE amount < 0 AND strftime('%Y-%m', date) = :month
        GROUP BY merchant
        ORDER BY total DESC
        LIMIT 1
    """)
    with engine.connect() as conn:
        row = conn.execute(sql, {"month": month}).mappings().first()
    return {"month": month, "top": row}

@router.get("/transport/last-3m")
def transport_last_3m():
    sql = text("""        SELECT strftime('%Y-%m', date) as month, ROUND(SUM(-amount),2) AS total
        FROM transaction
        WHERE amount < 0 AND category IN ('Transportation', 'Fuel', 'Ride-share')
          AND date >= date('now','-90 day')
        GROUP BY strftime('%Y-%m', date)
        ORDER BY month
    """)
    with engine.connect() as conn:
        rows = conn.execute(sql).mappings().all()
    return {"series": rows}

@router.get("/cashflow")
def cashflow(month: str | None = None):
    from datetime import date
    month = month or date.today().strftime("%Y-%m")
    sql = text("""        SELECT
          ROUND(SUM(CASE WHEN amount > 0 THEN amount ELSE 0 END),2) AS income,
          ROUND(SUM(CASE WHEN amount < 0 THEN -amount ELSE 0 END),2) AS expenses
        FROM transaction
        WHERE strftime('%Y-%m', date) = :month
    """)
    with engine.connect() as conn:
        row = conn.execute(sql, {"month": month}).mappings().first()
    income = float(row['income'] or 0)
    expenses = float(row['expenses'] or 0)
    return {"month": month, "income": income, "expenses": expenses, "net": round(income-expenses, 2)}
