from cryptography.fernet import Fernet
import os

key = Fernet.generate_key().decode()

# Записываем в чистый .env
with open('.env', 'w', encoding='utf-8') as f:
    f.write(f"FERNET_KEY={key}")

print(f"Файл .env создан. Ключ: {key}")