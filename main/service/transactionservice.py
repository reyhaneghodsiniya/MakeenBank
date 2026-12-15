VALID_PAYMENT_CATEGORIES = {
    "mobile_charge",
    "bill_payment",
    "internet_package",
    "gift_card",
    "other"
}
class TransactionService(BaseServices):

    def __init__(self, pool, user_repository, transaction_repository):
        self.pool = pool
        self.user_repository = user_repository 
        self.transaction_repository = transaction_repository

    def _validate_amount(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        
    async def _check_balance(self, user_id, amount, conn):
        balance = await self.user_repository.get_user_balance_for_update(user_id,conn=conn)
        if amount > balance[0]:
            raise ValueError("Insufficient balance. Please enter a valid amount.")
        
    async def _change_balance(self, user_id, amount, transaction_type,transaction_category=None, conn=None):
        await self.user_repository.update_balance(user_id,amount if transaction_type == "deposit" else -amount,conn=conn)
        await self.transaction_repository.add_transaction(user_id,transaction_type,transaction_category,amount,conn=conn)
        
    async def deposit(self, user_id, amount):
        self._validate_amount(amount)
        async with self.pool.connection() as conn:
            async with conn.transaction():
                await self._change_balance(user_id, amount, "deposit", conn=conn)
                
    async def withdraw(self, user_id, amount):
        self._validate_amount(amount)
        async with self.pool.connection() as conn:
            async with conn.transaction():
                await self._check_balance(user_id, amount, conn)
                await self._change_balance(user_id, amount, "withdraw", conn=conn)
                
    async def transfer(self, user_id, account_number, amount):
        self._validate_amount(amount)
        async with self.pool.connection() as conn:
            async with conn.transaction():
                await self._check_balance(user_id, amount, conn)
                receiver = await self.user_repository.get_user_by_accountnumber(account_number,conn=conn)
                if receiver is None:
                    raise ValueError("Receiver account not found.")
                receiver_id = receiver[0]
                if receiver_id == user_id:
                    raise ValueError("You cannot transfer money to your own account.")
                await self._change_balance(user_id, amount, "transfer", conn=conn)
                await self._change_balance(receiver_id, amount, "deposit", conn=conn)
                
    async def payment(self, user_id, amount, transaction_category):
        self._validate_amount(amount)
        if transaction_category not in VALID_PAYMENT_CATEGORIES:
            raise ValueError("Invalid payment category.")
        async with self.pool.connection() as conn:
            async with conn.transaction():
                await self._check_balance(user_id, amount, conn)
                await self._change_balance(user_id,amount,"payment",transaction_category,conn)
    async def search_transaction(self,admin_id,transaction_id):
        admin = await self.user_repository.get_user_by_id(admin_id)
        if admin.role != "admin":
            raise PermissionError("Access denied.")
        return await self.transaction_repository.get_transaction_by_id(transaction_id)

    async def show_all_transactions(self,admin_id):
        admin = await self.user_repository.get_user_by_id(admin_id)
        if admin.role != "admin":
            raise PermissionError("Access denied.")
        return await self.transaction_repository.get_all_transactions()
    
    async def show_recant_transactions(self,admin_id):
        admin = await self.user_repository.get_user_by_id(admin_id)
        if admin.role != "admin":
            raise PermissionError("Access denied.")
        return await self.transaction_repository.get_recent_transactions()
    
    async def show_transaction_by_date_range(self,admin_id):
        admin = await self.user_repository.get_user_by_id(admin_id)
        if admin.role != "admin":
            raise PermissionError("Access denied.")
        return await self.transaction_repository.get_transaction_by_date_range()