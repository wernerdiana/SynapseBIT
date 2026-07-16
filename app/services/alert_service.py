import time # Добавляем стандартный таймер
from app.core.config import CHANNEL_ID
from app.core.safe_sender import safe_sender
from presentation.telegram.formatter import TelegramFormatter
from app.core.logger import logger # Подтягиваем твой логгер

class AlertService:
    def __init__(self, bot):
        self.bot = bot
        self.formatter = TelegramFormatter()

    async def send_alert(self, bot, event: dict):
        if not event or "score" not in event:
            return
        rust_time = event.get('timestamp') 
        if rust_time:
            # Считаем разницу между "сейчас" и временем в Rust (в миллисекундах)
            latency_ms = int((time.time() - rust_time) * 1000)
            # Записываем скорость в лог — теперь ты увидишь её в synapse.log!
            logger.info(f"⏱ [LATENCY] Token {event.get('token_symbol')} processed in {latency_ms}ms")
            # Докидываем метрику в event, чтобы форматтер мог вывести её в ТГ
            event['latency_ms'] = latency_ms

        try:
            msg = self.formatter.format(event)
        except Exception:
            msg = self._fallback(event)

        await safe_sender.send(
            bot,
            CHANNEL_ID,
            msg,
            parse_mode="HTML"
        )

    def _fallback(self, event: dict):
        latency_str = f"Latency: {event.get('latency_ms')}ms\n" if event.get('latency_ms') else ""
        return (
            f"🚨 ALERT\n"
            f"Token: {event.get('token_symbol')}\n"
            f"Amount: {event.get('amount')}\n"
            f"Score: {event.get('score')}\n"
            f"{latency_str}"
        )
