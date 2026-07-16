class UserRegistry:

    def __init__(self):
        self.users = {}  # telegram_id -> {"premium": bool}

    def is_premium(self, user_id: int) -> bool:
        return self.users.get(user_id, {}).get("premium", False)

    def set_premium(self, user_id: int, value: bool):
        self.users[user_id] = {"premium": value}