import asyncio
from solana.rpc.async_api import AsyncClient
import os

WALLETS = ["твой_кошелек_1", "твой_кошелек_2"] 

async def check():
    rpc = os.getenv("RPC_URL", "https://api.mainnet-beta.solana.com")
    client = AsyncClient(rpc)
    
    print(f" Проверка кошельков через: {rpc}")
    for wallet in WALLETS:
        try:
            balance = await client.get_balance(wallet)
            sol = balance.value / 10**9
            status = "🟢 ЖИВОЙ" if sol > 0 else "🔴 ПУСТОЙ/МЕРТВЫЙ"
            print(f"Wallet: {wallet[:10]}... | SOL: {sol:.4f} | {status}")
        except Exception as e:
            print(f"Ошибка с кошельком {wallet[:10]}: {e}")
    await client.close()

if __name__ == "__main__":
    asyncio.run(check())