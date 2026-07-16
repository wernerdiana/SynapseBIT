import os
from cryptography.fernet import Fernet
from dotenv import load_dotenv

load_dotenv()
fernet_key = os.getenv("FERNET_KEY")
if not fernet_key:
    print("? ??????: FERNET_KEY ?? ?????? ? .env!")
    exit(1)

RAW_PRIVATE_KEY = "???_????_????"
f = Fernet(fernet_key.encode())
print(f"ENCRYPTED_PRIVATE_KEY={f.encrypt(RAW_PRIVATE_KEY.encode()).decode()}")
