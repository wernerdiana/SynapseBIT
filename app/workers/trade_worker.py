import asyncio
import logging
from app.core.http import http_session
from app.services.whale_detector import WhaleDetector
from app.services.signal_scorer import SignalScorer
from app.services.market_service import MarketService

class LegacyWhaleWorker:
    def __init__(self, alert_callback):
        self.alert_callback = alert_callback
        self.detector = WhaleDetector()
        self.scorer = SignalScorer()
        self.market = MarketService()
        self.running = True
        self.wallets = []  # сюда можно вставить старые кошельки
        self.seen = set()

    async def run(self):
        logging.info("🐋 LegacyWhaleWorker started")
        while self.running:
            if not http_session.session:
                await asyncio.sleep(2)
                continue

            market = await self.market.get_context(http_session.session)

            for wallet in self.wallets:
                signals = await self.detector.analyze_wallet(http_session.session, wallet)
                for signal in signals:
                    sig = signal["signature"]
                    if sig in self.seen:
                        continue
                    self.seen.add(sig)

                    scored = self.scorer.score(signal, market)
                    if scored["score"] < 80:
                        continue

                    event = {**signal, **scored}
                    await self.alert_callback(event)

            await asyncio.sleep(5)

    async def stop(self):
        self.running = False
        logging.info("🐋 LegacyWhaleWorker stopped")