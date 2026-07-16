class PaymentService:

    async def check_subscription(self, user_id: int) -> bool:
        return user_id == 6104107413