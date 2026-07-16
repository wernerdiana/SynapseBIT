import asyncio
import logging
import json

logger = logging.getLogger(__name__)


class HeliusWorker:
    def __init__(self, rpc_url: str, pipeline):
        self.rpc_url = rpc_url
        self.pipeline = pipeline

    async def run(self):
        logger.info("🚀 Helius Worker started (Polling Mode)")
        # Берем сессию из pipeline, так как она там уже инициализирована
        session = self.pipeline.trade_manager.http_session.session

        while True:
            try:
                payload = {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "getSignaturesForAddress",
                    "params": ["So11111111111111111111111111111111111111112", {"limit": 1}]
                }

                async with session.post(self.rpc_url, json=payload) as response:
                    data = await response.json()

                    if "result" in data and data["result"]:
                        tx = data["result"][0]
                        # Пропускаем через конвейер
                        await self.pipeline.process(tx)

                await asyncio.sleep(2)  # Не спамим API

            except Exception as e:
                logger.error(f"❌ Polling error: {e}")
                await asyncio.sleep(5)