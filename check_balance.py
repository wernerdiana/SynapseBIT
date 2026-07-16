import asyncio

from solders.keypair import Keypair
from solana.rpc.async_api import AsyncClient

from app.core.crypto import decrypt_key

import os
from dotenv import load_dotenv

load_dotenv()


async def main():

    encrypted = os.getenv(
        "ENCRYPTED_PRIVATE_KEY"
    )

    private = decrypt_key(encrypted)

    kp = Keypair.from_bytes(private)

    print(f"🟢 WALLET: {kp.pubkey()}")

    async with AsyncClient(
        "https://api.mainnet-beta.solana.com"
    ) as client:

        balance = await client.get_balance(
            kp.pubkey()
        )

        sol = balance.value / 1_000_000_000

        print(f" BALANCE: {sol} SOL")


if __name__ == "__main__":
    asyncio.run(main())