from aiogram import Router, types
from app.services.ai_service import AIService

router = Router()
service = AIService()


@router.message()
async def handle(message: types.Message):

    if not message.text:
        return

    await message.bot.send_chat_action(
        chat_id=message.chat.id,
        action="typing"
    )

    try:
        response = await service.answer(message.text)
    except Exception:
        response = "⚠️ AI temporarily unavailable"

    await message.answer(response)