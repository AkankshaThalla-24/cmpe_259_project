from fastapi import FastAPI
from api.routes_expenses import router as expenses_router
from api.routes_bills import router as bills_router
from api.routes_subscriptions import router as subs_router
from api.routes_budget import router as budget_router
from api.routes_analytics import router as analytics_router
from api.routes_portfolio import router as portfolio_router
from api.routes_ai import router as ai_router

app = FastAPI(title="Finance VA", version="0.1.0")

@app.get("/health")
def health():
    return {"status": "ok"}

# Mount routers
app.include_router(expenses_router, prefix="/expenses", tags=["expenses"])
app.include_router(bills_router, prefix="/bills", tags=["bills"])
app.include_router(subs_router, prefix="/subscriptions", tags=["subscriptions"])
app.include_router(budget_router, prefix="/budget", tags=["budget"])
app.include_router(analytics_router, prefix="/analytics", tags=["analytics"])
app.include_router(portfolio_router, prefix="/portfolio", tags=["portfolio"])
app.include_router(ai_router, prefix="/ai", tags=["ai"])

