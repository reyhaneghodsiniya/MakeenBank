class TransactionService:

    def __init__(self, pool, user_repository, transaction_repository):
        self.pool = pool
        self.user_repository = user_repository # بخطر DI ایمپورت نمیکنیم 
        self.transaction_repository = transaction_repository

    async def deposit(self, user_id, amount):
        if amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        async with self.pool.connection() as conn:
            async with conn.transaction():
                await self.user_repository.update_balance(user_id,amount,conn=conn)
                await self.transaction_repository.add_transaction(user_id,"deposit",None,amount,conn=conn)
    async def withdraw(self, user_id, amount):
        if amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        async with self.pool.connection() as conn:
            async with conn.transaction():
                balance = await self.user_repository.get_user_balance_for_update(user_id,conn=conn)
                if amount > balance[0]:# خروجی fetchone تاپله
                    raise ValueError("Insufficient balance. Please enter a valid amount.")# تو هندلر مدیریتش میکنیم
                await self.user_repository.update_balance(user_id, -amount, conn=conn)
                await self.transaction_repository.add_transaction(user_id, "withdraw", None, amount, conn=conn)
    async def transfer(self,user_id,account_number,amount):
        if amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        async with self.pool.connection() as conn:
            async with conn.transaction():
                balance = await self.user_repository.get_user_balance_for_update(user_id,conn=conn)
                if amount > balance[0]:
                    raise ValueError("Insufficient balance. Please enter a valid amount.")
                receiver =await self.user_repository.get_user_by_accountnumber(account_number,conn=conn)
                if receiver is None:
                    raise ValueError("Receiver account not found.")
                receiver_id=receiver[0]
                if receiver_id == user_id:
                    raise ValueError("You cannot transfer money to your own account.")
                await self.user_repository.update_balance(user_id, -amount, conn=conn)
                await self.transaction_repository.add_transaction(user_id, "transfer", None, amount, conn=conn)
                await self.user_repository.update_balance(receiver_id,amount,conn=conn)
                await self.transaction_repository.add_transaction(receiver_id, "transfer", None, amount, conn=conn)
                
# dead lock هر دو رو قفل کنی دد لاک به وجود میاد در  بعضی شرایط مثل آ میخواد به بی انتقال بده بی هم به آ در این شرایط منتظر هم میمونن 