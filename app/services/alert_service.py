from app.core.config import CHANNEL_ID
from app.core.safe_sender import safe_sender
from presentation.telegram.formatter import TelegramFormatter


class AlertService:
    def __init__(self, bot):
        self.bot = bot
        self.formatter = TelegramFormatter()

    async def send_alert(self, bot, event: dict):
        if not event or "score" not in event:
            return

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
        return (
            f"🚨 ALERT\n"
            f"Token: {event.get('token_symbol')}\n"
            f"Amount: {event.get('amount')}\n"
            f"Score: {event.get('score')}\n"
        )