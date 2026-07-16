# app/database/repositories/signal_repo.py
import logging
from sqlalchemy.exc import IntegrityError
from app.database.db import SessionLocal
from app.database.models import Signal

class SignalRepo:
    async def save(self, data: dict) -> bool:
        required = ["wallet", "signature", "type", "amount"]
        if not all(key in data for key in required):
            logging.error(f" Сигнал содержит неполные данные: {data.keys()}")
            return False

        async with SessionLocal() as session:
            try:
                signal = Signal(
                    wallet=data["wallet"],
                    signature=data["signature"],
                    type=data["type"],
                    amount=data["amount"]
                )
                session.add(signal)
                await session.commit()
                logging.info(f"✅ Сигнал записан: {data['signature']}")
                return True
            except IntegrityError:
                await session.rollback()
                logging.warning(f"⚠️ Дубликат сигнала пропущен: {data['signature']}")
                return False
            except Exception as e:
                await session.rollback()
                logging.error(f" Ошибка БД: {e}")
                return False