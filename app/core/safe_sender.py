import asyncio
import random
from aiogram.exceptions import TelegramRetryAfter


class SafeSender:
    """
    Safe Telegram sender:
    - protects from FloodWait (TelegramRetryAfter)
    - prevents concurrent spam
    - stabilizes message flow
    """

    def __init__(self):
        self._lock = asyncio.Lock()
        self._last_send = 0.0

    async def send(self, bot, chat_id: int, text: str, **kwargs):

        async with self._lock:

            while True:
                try:
                    msg = await bot.send_message(
                        chat_id,
                        text,
                        **kwargs
                    )

                    self._last_send = asyncio.get_event_loop().time()
                    return msg

                except TelegramRetryAfter as e:
                    await asyncio.sleep(e.retry_after + 1)

                except Exception:
                    await asyncio.sleep(2)
                    return None


safe_sender = SafeSender()