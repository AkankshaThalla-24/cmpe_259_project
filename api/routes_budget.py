from fastapi import APIRouter
from pydantic import BaseModel
from sqlalchemy import text
from db.session import engine

router = APIRouter()

class BudgetIn(BaseModel):
    user_id: int | None = 1
    category: str
    month: str  # YYYY-MM
    amount: float
    alert_threshold_pct: float = 0.8

@router.post("")
def create_or_update(b: BudgetIn):
    upsert = text("""        INSERT INTO budget(user_id, category, month, amount, alert_threshold_pct)
        VALUES(:user_id, :category, :month, :amount, :alert_threshold_pct)
        ON CONFLICT(category, month) DO UPDATE SET
            amount=excluded.amount,
            alert_threshold_pct=excluded.alert_threshold_pct
    """)
    # Create a unique index for (category, month) is recommended in migration; SQLite upsert depends on it.
    with engine.connect() as conn:
        try:
            conn.execute(upsert, b.model_dump())
            conn.commit()
        except Exception as e:
            return {"ok": False, "error": str(e)}
    return {"ok": True, "budget": b.model_dump()}

@router.get("/alert")
def budget_alert(category: str, month: str):
    sql = text("""    WITH m AS (
      SELECT COALESCE(SUM(-amount),0) AS spent
      FROM transaction
      WHERE category = :cat AND date BETWEEN :start AND :end AND amount < 0
    )
    SELECT m.spent as spent, b.amount as budget, b.alert_threshold_pct as threshold,
           CASE WHEN m.spent >= b.amount*b.alert_threshold_pct THEN 1 ELSE 0 END AS trigger
    FROM m JOIN budget b ON b.category=:cat AND b.month=:month
    """)
    start = f"{month}-01"
    end = f"{month}-31"
    with engine.connect() as conn:
        row = conn.execute(sql, {"cat": category, "month": month, "start": start, "end": end}).mappings().first()
    return row or {"error": "budget not found"}
