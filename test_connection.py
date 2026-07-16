from solana.rpc.async_api import AsyncClient
import asyncio

async def main():

    async with AsyncClient("https://api.mainnet-beta.solana.com") as client:
        version = await client.get_version()
        print(f" Узел жив. Версия: {version.value}")

asyncio.run(main())