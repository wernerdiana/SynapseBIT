import requests

try:
    r = requests.get("https://api.telegram.org", timeout=5)
    print(f" СЕТЬ ЖИВА! Статус: {r.status_code}")
    print("Если тут 200 или 401 — твой интернет в порядке.")
except Exception as e:
    print(f" СЕТЬ МЕРТВА: {e}")
    print(" Ошибка сети ")
    