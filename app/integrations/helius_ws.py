import json
import asyncio
import websockets

from app.core.config import HELIUS_API_KEY
from app.core.logger import logger


class HeliusWebsocket:

    WS_URL = f"wss://atlas-mainnet.helius-rpc.com/?api-key={HELIUS_API_KEY}"

    def __init__(self):
        self.ws = None

    async def connect(self):

        self.ws = await websockets.connect(
            self.WS_URL,
            ping_interval=20,
            ping_timeout=20,
            max_size=10_000_000
        )

        logger.info("🟢 Helius WS connected")

    async def subscribe_wallet(self, wallet: str):

        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "accountSubscribe",
            "params": [
                wallet,
                {
                    "encoding": "jsonParsed",
                    "commitment": "confirmed"
                }
            ]
        }

        await self.ws.send(json.dumps(payload))

        logger.info(f"👁 subscribed: {wallet}")

    async def listen(self):

        while True:

            try:

                msg = await self.ws.recv()

                yield json.loads(msg)

            except Exception as e:

                logger.error(f"WS ERROR: {e}")

                await asyncio.sleep(3)