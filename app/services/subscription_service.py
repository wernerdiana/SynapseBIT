from sqlalchemy import select
from app.database.db import SessionLocal
from app.database.models import User


class SubscriptionService:
    """
    Subscription tiers:
    - FREE  -> нет premium
    - PRO   -> is_premium=True (в будущем расширится)
    """

    async def get_tier(self, telegram_id: int) -> str:

        async with SessionLocal() as session:

            result = await session.execute(
                select(User).where(
                    User.telegram_id == str(telegram_id)
                )
            )

            user = result.scalar_one_or_none()

            if not user:
                return "FREE"

            if user.is_premium:
                return "PRO"

            return "FREE"