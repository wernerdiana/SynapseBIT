import aiohttp


URL = (
    "https://api.coingecko.com/api/v3/simple/price"
    "?ids=bitcoin,solana"
    "&vs_currencies=usd"
)


class CoinGeckoClient:

    async def get_prices(
        self,
        session: aiohttp.ClientSession
    ):

        async with session.get(
            URL,
            timeout=aiohttp.ClientTimeout(total=10)
        ) as response:

            response.raise_for_status()

            return await response.json()