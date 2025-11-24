from sqlalchemy import Column, Integer, String, Text, Date, ForeignKey, Numeric, Boolean, Float
from sqlalchemy.orm import relationship, Mapped, mapped_column
from .session import Base

class Account(Base):
    __tablename__ = "account"
    id: Mapped[int] = mapped_column(primary_key=True)
    type: Mapped[str] = mapped_column(String, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    institution: Mapped[str | None] = mapped_column(String, nullable=True)

    transactions = relationship("Transaction", back_populates="account")
    holdings = relationship("Holding", back_populates="account")

class Transaction(Base):
    __tablename__ = "transaction"
    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("account.id"), nullable=False)
    date: Mapped[str] = mapped_column(Date, nullable=False)
    amount: Mapped[float] = mapped_column(Numeric, nullable=False)
    currency: Mapped[str] = mapped_column(String, default="USD")
    merchant: Mapped[str | None] = mapped_column(String)
    category: Mapped[str | None] = mapped_column(String)
    subcategory: Mapped[str | None] = mapped_column(String)
    memo: Mapped[str | None] = mapped_column(Text)
    is_recurring: Mapped[bool] = mapped_column(Boolean, default=False)

    account = relationship("Account", back_populates="transactions")

class Bill(Base):
    __tablename__ = "bill"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    vendor: Mapped[str | None] = mapped_column(String)
    due_date: Mapped[str] = mapped_column(Date, nullable=False)
    amount: Mapped[float] = mapped_column(Numeric, nullable=False)
    autopay: Mapped[bool] = mapped_column(Boolean, default=False)
    min_payment: Mapped[float | None] = mapped_column(Numeric)
    is_subscription: Mapped[bool] = mapped_column(Boolean, default=False)
    frequency: Mapped[str | None] = mapped_column(String)

class Subscription(Base):
    __tablename__ = "subscription"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    vendor: Mapped[str | None] = mapped_column(String)
    amount: Mapped[float] = mapped_column(Numeric, nullable=False)
    period: Mapped[str] = mapped_column(String, nullable=False)  # monthly/annual
    next_renewal: Mapped[str] = mapped_column(Date, nullable=False)

class Budget(Base):
    __tablename__ = "budget"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int | None] = mapped_column(Integer)
    category: Mapped[str] = mapped_column(String, nullable=False)
    month: Mapped[str] = mapped_column(String, nullable=False)  # YYYY-MM
    amount: Mapped[float] = mapped_column(Numeric, nullable=False)
    alert_threshold_pct: Mapped[float] = mapped_column(Float, default=0.8)

class RateSnapshot(Base):
    __tablename__ = "rate_snapshot"
    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[str] = mapped_column(String, nullable=False)  # stock/savings_apr/inflation
    symbol_or_source: Mapped[str] = mapped_column(String, nullable=False)
    value: Mapped[float] = mapped_column(Float, nullable=False)
    asof_date: Mapped[str] = mapped_column(Date, nullable=False)

class Holding(Base):
    __tablename__ = "holding"
    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("account.id"), nullable=False)
    symbol: Mapped[str] = mapped_column(String, nullable=False)
    quantity: Mapped[float] = mapped_column(Float, nullable=False)
    cost_basis: Mapped[float | None] = mapped_column(Float)

    account = relationship("Account", back_populates="holdings")

class UserPreference(Base):
    __tablename__ = "user_preference"
    id: Mapped[int] = mapped_column(primary_key=True)
    tz: Mapped[str] = mapped_column(String, default="America/Los_Angeles")
    currency: Mapped[str] = mapped_column(String, default="USD")
    notify_channel: Mapped[str] = mapped_column(String, default="console")
    email: Mapped[str | None] = mapped_column(String)