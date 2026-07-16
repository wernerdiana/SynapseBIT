from aiogram import Dispatcher

from app.bot.handlers.start_handler import router as start_router
from app.bot.handlers.ai_handler import router as ai_router


def create_dispatcher():
    dp = Dispatcher()
    dp.include_router(start_router)
    dp.include_router(ai_router)
    return dp