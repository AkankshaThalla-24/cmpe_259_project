from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from pathlib import Path
from pydantic import BaseModel
import os

class Settings(BaseModel):
    database_url: str = "sqlite:///" + str(Path(__file__).resolve().parent / ".." / "finance_va.db")
    allow_online: bool = False  # use cached providers by default
    tz: str = "America/Los_Angeles"


settings = Settings()
engine = create_engine(settings.database_url, future=True, echo=False)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

class Base(DeclarativeBase):
    pass
