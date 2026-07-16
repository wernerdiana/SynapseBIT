import asyncio
import time
from collections import defaultdict
from app.core.safe_sender import safe_sender


class DeliveryEngine:

    def __init__(self, bot, subscription_service):
        self.bot = bot
        self.subscription = subscription_service
        self.queue = asyncio.Queue(maxsize=1000)
        self.last_send = defaultdict(float)
        self.running = False

    async def start(self):
        self.running = True
        asyncio.create_task(self._worker())

    async def stop(self):
        self.running = False

    async def send(self, event: dict):
        await self.queue.put(event)

    async def _worker(self):
        while self.running:
            event = await self.queue.get()

            try:
                await self._process(event)
            except Exception:
                pass
            finally:
                self.queue.task_done()

    async def _process(self, event: dict):

        chat_id = event.get("user_id") or event.get("chat_id") or -1002438551681

        tier = await self.subscription.get_tier(chat_id)
        score = event.get("score", 0)

        if tier == "FREE" and score < 85:
            return

        if tier == "PRO" and score < 70:
            return

        now = time.time()
        if now - self.last_send[chat_id] < 2.5:
            return

        self.last_send[chat_id] = now

        msg = self._format(event, tier)

        await safe_sender.send(
            self.bot,
            chat_id,
            msg,
            parse_mode="HTML",
            disable_web_page_preview=True
        )

    def _format(self, e, tier):
        return f"""
 SMART MONEY FLOW

Token: {e.get('token_symbol')}
Score: {e.get('score')}

 Amount: {e.get('amount')} SOL
 Cluster: {e.get('cluster_size', 0)}

 Flow: {e.get('flow_type')}
 Tier: {tier}
"""