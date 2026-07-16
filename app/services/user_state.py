class UserState:

    def __init__(self):
        self.usage = {}  # user_id -> count

    def add_usage(self, user_id: int):
        self.usage[user_id] = self.usage.get(user_id, 0) + 1

    def get_usage(self, user_id: int) -> int:
        return self.usage.get(user_id, 0)