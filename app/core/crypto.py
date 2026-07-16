from cryptography.fernet import Fernet
from app.core.config import FERNET_KEY

try:
    cipher_suite = Fernet(FERNET_KEY)
    print(" Крипто-модуль инициализирован.")
except Exception as e:
    raise ValueError(f" ОШИБКА КРИПТОГРАФИИ: Невалидный ключ. Ошибка: {e}")

def decrypt_key(encrypted_data_str: str) -> bytes:
    return cipher_suite.decrypt(encrypted_data_str.encode('utf-8'))