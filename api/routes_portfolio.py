from fastapi import APIRouter
from sqlalchemy import text
from db.session import engine

router = APIRouter()

@router.get("/impact")
def portfolio_impact(symbol: str = "TSLA"):
    # Simulated quote via cached RateSnapshot (kind='stock')
    quote_sql = text("SELECT value, asof_date FROM rate_snapshot WHERE kind='stock' AND symbol_or_source=:sym ORDER BY asof_date DESC LIMIT 1")
    # Holdings for symbol
    hold_sql = text("SELECT quantity, cost_basis FROM holding WHERE symbol=:sym")
    with engine.connect() as conn:
        q = conn.execute(quote_sql, {"sym": symbol}).mappings().first()
        holds = conn.execute(hold_sql, {"sym": symbol}).mappings().all()
    if not q or not holds:
        return {"symbol": symbol, "error": "No quote or holdings"}
    price = float(q["value"])
    qty = sum(float(h["quantity"]) for h in holds)
    avg_cost = sum(float(h["quantity"])*float(h.get("cost_basis") or 0) for h in holds) / qty
    pnl = round((price - avg_cost) * qty, 2)
    return {"symbol": symbol, "price": price, "asof": str(q["asof_date"]), "quantity": qty, "avg_cost": round(avg_cost, 2), "pnl": pnl}
