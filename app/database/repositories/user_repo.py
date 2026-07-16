from sqlalchemy import select

from app.database.db import SessionLocal
from app.database.models import User


class UserRepo:

    async def get_or_create(self, telegram_id: str) -> User:

        async with SessionLocal() as session:

            result = await session.execute(
                select(User).where(
                    User.telegram_id == str(telegram_id)
                )
            )

            user = result.scalar_one_or_none()

            if user:
                return user

            user = User(
                telegram_id=str(telegram_id),
                is_premium=False
            )

            session.add(user)
            await session.commit()
            await session.refresh(user)

            return user

    async def set_premium(self, telegram_id: str, value: bool):

        async with SessionLocal() as session:

            result = await session.execute(
                select(User).where(
                    User.telegram_id == str(telegram_id)
                )
            )

            user = result.scalar_one_or_none()

            if not user:
                return

            user.is_premium = value

            await session.commit()