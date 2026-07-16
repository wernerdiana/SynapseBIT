from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from app.database.repositories.user_repo import UserRepo


router = Router()

repo = UserRepo()


@router.message(CommandStart())
async def start(message: Message):

    user = await repo.get_or_create(
        str(message.from_user.id)
    )

    if user.is_premium:

        text = (
            "🟢 Premium активен\n\n"
            "Добро пожаловать."
        )

    else:

        text = (
            "🔵 Бесплатный доступ\n\n"
            "Premium открывает realtime whale alerts."
        )

    await message.answer(text)