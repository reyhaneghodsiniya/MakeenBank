from main.service.baseservice import BaseServices


class InsufficientBalanceError(ValueError):
    """موجودی برای این عملیات کافی نیست."""


class ReceiverNotFoundError(ValueError):
    """حساب مقصد وجود ندارد یا غیرفعال است."""


class SelfTransferError(ValueError):
    """انتقال به حساب خود مجاز نیست."""


VALID_PAYMENT_CATEGORIES = {
    "mobile_charge",
    "bill_payment",
    "internet_package",
    "gift_card",
    "other"
}
class TransactionService(BaseServices):

    def __init__(self, pool, user_repository, transaction_repository):
        super().__init__(pool)
        self.user_repository = user_repository 
        self.transaction_repository = transaction_repository

    def _validate_amount(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        
    async def _check_balance(self, user_id, amount, conn):
        balance = await self.user_repository.get_user_balance_for_update(user_id,conn=conn)
        if amount > balance:
            raise InsufficientBalanceError("Insufficient balance. Please enter a valid amount.")
        
    async def _change_balance(self, user_id, amount, transaction_type,transaction_category=None, conn=None):
        await self.user_repository.update_balance(user_id,amount if transaction_type == "deposit" else -amount,conn=conn)
        await self.transaction_repository.add_transaction(
            {
                "user_id": user_id,
                "transaction_type": transaction_type,
                "transaction_category": transaction_category,
                "amount": amount,
            },
            conn=conn,
        )
        
    async def deposit(self, user_id, amount, conn=None):
        self._validate_amount(amount)

        if conn is not None:
            await self._change_balance(user_id, amount, "deposit", conn)
        else:
            async with self.get_connection_and_transaction() as conn:
                await self._change_balance(user_id, amount, "deposit", conn)
                
    async def withdraw(self, user_id, amount, conn=None):
        self._validate_amount(amount)
        if conn is not None:
            await self._check_balance(user_id, amount, conn)
            await self._change_balance(user_id, amount, "withdraw",conn)
        else:
            async with self.get_connection_and_transaction() as conn:
                await self._check_balance(user_id, amount, conn)
                await self._change_balance(user_id, amount, "withdraw", conn)
                
    async def find_receiver(self, user_id, account_number, conn=None):
        receiver = await self.user_repository.get_user_by_accountnumber(account_number, conn=conn)
        if receiver is None or not receiver.is_active:
            raise ReceiverNotFoundError("Receiver account not found.")
        if receiver.user_id == user_id:
            raise SelfTransferError("You cannot transfer money to your own account.")
        return receiver
<<<<<<< HEAD

    async def transfer(self, user_id, account_number, amount):
        self._validate_amount(amount)
        async with self.get_connection_and_transaction() as conn:
                receiver = await self.find_receiver(user_id, account_number, conn)
                # قفل دو حساب همیشه به ترتیب user_id گرفته می‌شود تا دو انتقال هم‌زمانِ برعکس، deadlock نشوند
                for locked_id in sorted((user_id, receiver.user_id)):
                    await self.user_repository.get_user_balance_for_update(locked_id, conn=conn)
                await self._check_balance(user_id, amount, conn)
                await self._change_balance(user_id, amount, "transfer", conn=conn)
                await self._change_balance(receiver.user_id, amount, "deposit", conn=conn)

=======
             
    async def transfer(self, user_id, account_number, amount, conn=None):
        self._validate_amount(amount)
        receiver = await self.find_receiver(user_id,account_number,conn)
        receiver_id=receiver.user_id
        if conn is not None:
            await self.withdraw(user_id, amount, conn=conn)
            await self.deposit(receiver_id, amount, conn=conn)
        else:
            async with self.get_connection_and_transaction() as conn:
                await self.withdraw(user_id, amount, conn=conn)
                await self.deposit(receiver_id, amount, conn=conn)
    
                
>>>>>>> origin/master
    async def payment(self, user_id, amount, transaction_category):
        self._validate_amount(amount)
        if transaction_category not in VALID_PAYMENT_CATEGORIES:
            raise ValueError("Invalid payment category.")
        async with self.get_connection_and_transaction() as conn:
                await self._check_balance(user_id, amount, conn)
                await self._change_balance(user_id,amount,"payment",transaction_category,conn)
                
    async def search_transaction(self,admin_id,transaction_id):
        await self.check_admin(admin_id)
        return await self.transaction_repository.get_transacton_by_id(transaction_id)

    async def show_all_transactions(self,admin_id):
        await self.check_admin(admin_id)
        return await self.transaction_repository.get_all_transactions()
    
    async def show_recant_transactions(self,admin_id):
        await self.check_admin(admin_id)
        return await self.transaction_repository.recent_transactions()
    
    async def show_transaction_by_date_range(self,admin_id,start_date,end_date):
        await self.check_admin(admin_id)
        return await self.transaction_repository.get_transaction_by_date_range(start_date,end_date)

    async def show_user_transactions(self, user_id):
        """تراکنش‌های یک ماه اخیر خود کاربر."""
        return await self.transaction_repository.get_recent_transactions(user_id)