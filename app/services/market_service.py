import time
import aiohttp

from app.integrations.coingecko_client import CoinGeckoClient
from app.core.logger import logger


class MarketService:

    CACHE_TTL = 60

    def __init__(self):
        self.client = CoinGeckoClient()
        self.cache = None
        self.cache_ts = 0

    async def get_context(self, session: aiohttp.ClientSession):
        now = time.time()

        if self.cache and (now - self.cache_ts < self.CACHE_TTL):
            return self.cache

        try:
            prices = await self.client.get_prices(session)
            btc = prices["bitcoin"]["usd"]
            sol = prices["solana"]["usd"]

            self.cache = {
                "btc": btc,
                "sol": sol,
                "summary": f"BTC ${btc} | SOL ${sol}"
            }
            self.cache_ts = now
            return self.cache

        except Exception as e:
            logger.error(f"Market fetch failed: {e}")
            return self.cache or {
                "btc": 0,
                "sol": 0,
                "summary": "market unavailable"
            }

    async def get_token_info(self, token_address: str):
        # В будущем сюда добавим запрос к Jupiter или Helius для оценки риска
        return {
            "liquidity_usd": 100000,
            "risk_score": 10
        }