import os
from dotenv import load_dotenv

load_dotenv()

FERNET_KEY = os.getenv("FERNET_KEY")
ENCRYPTED_PRIVATE_KEY = os.getenv("ENCRYPTED_PRIVATE_KEY")
DATABASE_URL = "sqlite+aiosqlite:///./database.db"


if not FERNET_KEY:
    raise ValueError(" ОШИБКА: FERNET_KEY не найден в .env!")
if not ENCRYPTED_PRIVATE_KEY:
    raise ValueError(" ОШИБКА: ENCRYPTED_PRIVATE_KEY не найден в .env!")