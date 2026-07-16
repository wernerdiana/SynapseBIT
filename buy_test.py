import asyncio
import os
import traceback
from dotenv import load_dotenv
from pathlib import Path

from solders.keypair import Keypair
from app.core.crypto import decrypt_key
from app.services.trade_manager import TradeManager

load_dotenv(Path(".env"))


async def main():
    encrypted_key = os.getenv("ENCRYPTED_PRIVATE_KEY")

    if not encrypted_key:
        raise ValueError("ENCRYPTED_PRIVATE_KEY missing")

    private_bytes = decrypt_key(encrypted_key)
    keypair = Keypair.from_bytes(private_bytes)

    rpc_url = "https://api.mainnet-beta.solana.com"

    token_to_buy = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"

    print(" BUY TEST STARTED")

    manager = TradeManager(rpc_url, keypair)

    try:
        print(" execute_buy отсутствует в проекте")
        print("Wallet:", keypair.pubkey())

    except Exception:
        print(" BUY FAILED")
        traceback.print_exc()

    finally:
        await manager.close()
        print(" CLOSED")


if __name__ == "__main__":
    asyncio.run(main())