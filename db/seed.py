from datetime import date, timedelta
import random
from sqlalchemy.orm import Session
from .session import engine, Base, SessionLocal
from .models import Account, Transaction, Bill, Subscription, Budget, RateSnapshot, Holding, UserPreference

CATEGORIES = [
    ("Groceries", ["SuperMart", "FreshFoods", "GreenGrocer"]),
    ("Dining", ["PizzaHub", "SushiWay", "BurgerTown", "Cafe Azul"]),
    ("Transportation", ["Uber", "Lyft", "CityGas", "MetroPass"]),
    ("Utilities", ["City Electric", "H2O Water", "GasCo"]),
    ("Entertainment", ["Netflux", "CineMax", "GameBox"]),
    ("Health", ["PharmaOne", "GymPro"]),
]

def seed():
    Base.metadata.create_all(engine)
    session: Session = SessionLocal()
    try:
        # Accounts
        chk = Account(type="checking", name="Everyday Checking", institution="MyBank")
        cc = Account(type="credit", name="Rewards Credit", institution="MyBank")
        br = Account(type="brokerage", name="Brokerage", institution="MyBroker")
        session.add_all([chk, cc, br])
        session.flush()

        # Holdings
        session.add_all([
            Holding(account_id=br.id, symbol="TSLA", quantity=10, cost_basis=150.0),
            Holding(account_id=br.id, symbol="AAPL", quantity=5, cost_basis=120.0),
        ])

        # User preference
        session.add(UserPreference(tz="America/Los_Angeles", currency="USD", notify_channel="console", email=None))

        # Transactions (last 9 months)
        today = date.today()
        start = today - timedelta(days=270)
        cur = start
        random.seed(42)
        while cur <= today:
            # 0-3 transactions per day
            for _ in range(random.randint(0, 3)):
                cat, merchants = random.choice(CATEGORIES)
                merchant = random.choice(merchants)
                amt = round(random.uniform(5, 120), 2)
                # negative for expense
                t = Transaction(account_id=cc.id, date=cur, amount=-amt, merchant=merchant, category=cat)
                session.add(t)
            # income twice a month
            if cur.day in (1, 15):
                session.add(Transaction(account_id=chk.id, date=cur, amount=2000.00, merchant="Payroll", category="Income"))
            cur += timedelta(days=1)

        # Bills
        upcoming = today.replace(day=1)
        bills = [
            Bill(name="Electricity", vendor="City Electric", due_date=upcoming + timedelta(days=5), amount=85.12, autopay=True, is_subscription=False, frequency="monthly"),
            Bill(name="Water", vendor="H2O Water", due_date=upcoming + timedelta(days=10), amount=42.79, autopay=False, is_subscription=False, frequency="monthly"),
            Bill(name="Internet", vendor="FiberNet", due_date=upcoming + timedelta(days=8), amount=60.00, autopay=True, is_subscription=True, frequency="monthly"),
            Bill(name="Credit Card", vendor="MyBank", due_date=upcoming + timedelta(days=15), amount=350.00, autopay=False, is_subscription=False, frequency="monthly"),
        ]
        session.add_all(bills)

        # Subscriptions
        subs = [
            Subscription(name="Netflux", vendor="Netflux", amount=15.99, period="monthly", next_renewal=upcoming + timedelta(days=8)),
            Subscription(name="Music+",
                         vendor="Music+",
                         amount=10.99,
                         period="monthly",
                         next_renewal=upcoming + timedelta(days=12)),
            Subscription(name="PrimeShip", vendor="PrimeShip", amount=139.00, period="annual", next_renewal=today.replace(month=12, day=20)),
        ]
        session.add_all(subs)

        # Budgets
        session.add_all([
            Budget(user_id=1, category="Groceries", month=today.strftime("%Y-%m"), amount=300.0, alert_threshold_pct=0.8),
            Budget(user_id=1, category="Dining", month=today.strftime("%Y-%m"), amount=200.0, alert_threshold_pct=0.8),
        ])

        # Rate snapshots (cached provider data example)
        session.add_all([
            RateSnapshot(kind="stock", symbol_or_source="TSLA", value=175.42, asof_date=today),
            RateSnapshot(kind="inflation", symbol_or_source="CPI_US", value=3.1, asof_date=today),
        ])

        session.commit()
        print("Seed completed.")
    finally:
        session.close()

if __name__ == "__main__":
    seed()
