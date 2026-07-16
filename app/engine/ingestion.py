class IngestionLayer:

    def __init__(self, redis=None):
        self.redis = redis
        self.local = set()

    async def is_duplicate(self, signature: str) -> bool:

        if signature in self.local:
            return True

        self.local.add(signature)

        # ограничение памяти
        if len(self.local) > 5000:
            self.local = set(list(self.local)[-2000:])

        return False