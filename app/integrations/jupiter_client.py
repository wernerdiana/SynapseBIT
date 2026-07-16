import logging
import aiohttp

logger = logging.getLogger(__name__)

class JupiterClient:
    BASE_URL = "https://quote-api.jup.ag/v6"

    def __init__(self, session: aiohttp.ClientSession):
        self.session = session

    async def get_quote(self, input_mint: str, output_mint: str, amount: int):
        params = {
            "inputMint": input_mint,
            "outputMint": output_mint,
            "amount": amount,
            "slippageBps": 50,  # 0.5% проскальзывание — жесткий щит от сэндвичей
        }
        async with self.session.get(f"{self.BASE_URL}/quote", params=params) as resp:
            if resp.status != 200:
                logger.error(f"Jupiter quote error: {await resp.text()}")
                return None
            return await resp.json()

    async def get_swap_data(self, quote_response: dict, user_public_key: str):
        payload = {
            "quoteResponse": quote_response,
            "userPublicKey": user_public_key,
            "wrapAndUnwrapSol": True,
            "prioritizationFeeLamports": {
                "autoMultiplier": 1.5
            }
        }
        async with self.session.post(f"{self.BASE_URL}/swap", json=payload) as resp:
            if resp.status != 200:
                logger.error(f"Jupiter swap error: {await resp.text()}")
                return None
            return await resp.json()
