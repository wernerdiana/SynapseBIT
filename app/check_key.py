import os
from dotenv import load_dotenv
from cryptography.fernet import Fernet
load_dotenv(verbose=True)

key = os.getenv('FERNET_KEY')

print(f" ДИАГНОСТИКА ")
print(f"Ключ, который нашел Python: '{key}'")

if key:
    try:
        f = Fernet(key.encode())
        print("СТАТУС: Ключ ВЕРНЫЙ, всё работает!")
    except Exception as e:
        print(f"СТАТУС: Ошибка при использовании ключа: {e}")
else:
    print("СТАТУС: FERNET_KEY не найден вообще!")