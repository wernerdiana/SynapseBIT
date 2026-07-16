from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String, Float, DateTime, Boolean, ForeignKey
from datetime import datetime


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    telegram_id: Mapped[str] = mapped_column(String, unique=True, index=True)
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)



class Signal(Base):
    __tablename__ = "signals"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    wallet: Mapped[str] = mapped_column(String, index=True)
    signature: Mapped[str] = mapped_column(String, unique=True, index=True)
    type: Mapped[str] = mapped_column(String)
    amount: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)



class UserSignal(Base):
    __tablename__ = "user_signals"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    signal_id: Mapped[int] = mapped_column(ForeignKey("signals.id"), index=True)
    delivered_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)



class PaperTrade(Base):
    __tablename__ = "paper_trades"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    token_mint: Mapped[str] = mapped_column(String, index=True)
    buy_tx: Mapped[str] = mapped_column(String, unique=True)
    buy_price_sol: Mapped[float] = mapped_column(Float)
    amount_tokens: Mapped[float] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String, default="OPEN", index=True)
    sell_tx: Mapped[str] = mapped_column(String, nullable=True)
    sell_price_sol: Mapped[float] = mapped_column(Float, nullable=True)
    roi_percent: Mapped[float] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    closed_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)
