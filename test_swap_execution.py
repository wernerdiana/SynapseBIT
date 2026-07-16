import asyncio
from solana.rpc.async_api import AsyncClient
from solders.pubkey import Pubkey
from dotenv import load_dotenv
import os

load_dotenv()


async def main():
 
    encrypted_key = " строка из шифратора "

    public_address = "8xpLNE25Q5cPUVdqat1Jk2zi6F8fANUMTnzADhpkkmXr"

    print(" Синапс, просыпаюсь...")

    async with AsyncClient("https://api.mainnet-beta.solana.com") as client:
        pubkey = Pubkey.from_string(public_address)
        try:
            balance = await client.get_balance(pubkey)
            sol_balance = balance.value / 1_000_000_000
            print(f" Баланс кошелька: {sol_balance} SOL")
            print(" Система готова к выполнению сделок!")
        except Exception as e:
            print(f" Ошибка подключения: {e}")


if __name__ == "__main__":
    asyncio.run(main())