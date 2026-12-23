from main.service.baseservice import BaseServices
from main.utils.expense_chart import create_expense_chart

class InsufficientBalanceError(ValueError):
    """موجودی برای این عملیات کافی نیست."""


class ReceiverNotFoundError(ValueError):
    """حساب مقصد وجود ندارد یا غیرفعال است."""


class SelfTransferError(ValueError):
    """انتقال به حساب خود مجاز نیست."""

VALID_PAYMENT_CATEGORIES = {
    "food",
    "shopping",
    "transport",
    "health",
    "services",
    "cash_withdrawal",
    "other"
}

class TransactionService(BaseServices):

    def __init__(self, pool, user_repository, transaction_repository,email_service):
        super().__init__(pool)
        self.user_repository = user_repository 
        self.transaction_repository = transaction_repository
        self.email_service = email_service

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
        
    async def deposit(self, user_id, amount,transaction_category= None,conn=None):
        self._validate_amount(amount)
        if conn is not None:
            await self._change_balance(user_id, amount, "deposit",transaction_category, conn)
        else:
            async with self.get_connection_and_transaction() as conn:
                await self._change_balance(user_id, amount, "deposit",transaction_category, conn)
            email = await self.user_repository.get_user_email(user_id)
            if email:
                try:
                    await self.email_service.send_email(
                        email,
                        "Deposit Notification",
                        f"An amount of {amount} has been deposited into your account."
                    )
                except Exception:
                    pass
                
    async def withdraw(self, user_id, amount,transaction_category, conn=None):
        self._validate_amount(amount)
        if transaction_category is not None and transaction_category not in VALID_PAYMENT_CATEGORIES:
            raise ValueError("Invalid payment category.")
        if conn is not None:
            await self._check_balance(user_id, amount, conn)
            await self._change_balance(user_id, amount, "withdraw",transaction_category,conn)
        else:
            async with self.get_connection_and_transaction() as conn:
                await self._check_balance(user_id, amount, conn)
                await self._change_balance(user_id, amount, "withdraw", transaction_category ,conn)
            email = await self.user_repository.get_user_email(user_id)
            if email:
                try:
                    await self.email_service.send_email(
                        email,
                        "Withdrawal Notification",
                        f"An amount of {amount} has been withdrawn from your account."
                    )
                except Exception:
                    pass
                    
    async def find_receiver(self, user_id, account_number, conn=None):
        receiver = await self.user_repository.get_user_by_accountnumber(account_number, conn=conn)
        if receiver is None or not receiver.is_active:
            raise ReceiverNotFoundError("Receiver account not found.")
        if receiver.user_id == user_id:
            raise SelfTransferError("You cannot transfer money to your own account.")
        return receiver
    #deadlock    
    async def transfer(self, user_id, account_number, amount,
        transaction_category=None, conn=None):
        self._validate_amount(amount)
        if conn is None:
            async with self.get_connection_and_transaction() as conn:
                receiver_id=await self.transfer(user_id, account_number, amount,transaction_category, conn=conn)
            sender_email = await self.user_repository.get_user_email(user_id)
            receiver_email = await self.user_repository.get_user_email(receiver_id)
            if sender_email:
                try:
                    await self.email_service.send_email(
                        sender_email,
                        "Transfer Notification",
                        f"An amount of {amount} has been transferred from your account."
                    )
                except Exception:
                    pass
            if receiver_email:
                try:
                    await self.email_service.send_email(
                        receiver_email,
                        "Transfer Notification",
                        f"An amount of {amount} has been transferred to your account."
                    )   
                except Exception:
                    pass
            return
        receiver = await self.find_receiver(user_id, account_number, conn)
        receiver_id = receiver.user_id
        for id in sorted([user_id, receiver_id]):
            await self.user_repository.get_user_balance_for_update(id, conn=conn)
        await self._check_balance(user_id, amount, conn)
        await self.user_repository.update_balance(user_id, -amount, conn=conn)
        await self.user_repository.update_balance(receiver_id, amount, conn=conn)
        await self.transaction_repository.add_transaction(
            {   "user_id": user_id,
                "transaction_type": "transfer",
                "transaction_category": None,
                "amount": amount
            },
            conn=conn
        )
        await self.transaction_repository.add_transaction(
            {   "user_id": receiver_id,
                "transaction_type": "transfer",
                "transaction_category": None,
                "amount": amount
            },
            conn=conn
        )
        return receiver_id
                  
    async def search_transaction(self,admin_id,transaction_id,conn=None):
        await self.check_admin(admin_id,conn)
        return await self.transaction_repository.get_transacton_by_id(transaction_id,conn)

    async def show_all_transactions(self,admin_id,conn=None):
        await self.check_admin(admin_id,conn)
        return await self.transaction_repository.get_all_transactions(conn)
    
    async def show_recant_transactions(self,admin_id,conn=None):
        await self.check_admin(admin_id,conn)
        return await self.transaction_repository.recent_transactions(conn)
    
    async def show_transaction_by_date_range(self,admin_id,start_date,end_date,conn=None):
        await self.check_admin(admin_id,conn)
        return await self.transaction_repository.get_transaction_by_date_range(start_date,end_date,conn)

    async def show_user_transactions(self, user_id,conn=None):
        return await self.transaction_repository.get_recent_transactions(user_id,conn)
    
    async def show_user_all_transactions(self,user_id,conn=None):
        return await self.transaction_repository.get_user_transactions(user_id,conn)
    
    async def show_user_transaction_by_date_range(self,user_id,start_date,end_date,conn=None):
        return await self.transaction_repository.get_user_transaction_by_date_range(user_id,start_date,end_date,conn)
    
    async def show_user_transaction_by_id(self, user_id, transaction_id, conn=None):
        return await self.transaction_repository.get_user_transacton_by_id(transaction_id, user_id, conn)
    
    async def show_user_expense_chart(self, user_id, conn=None):
        expenses = await self.transaction_repository.get_user_monthly_expenses(user_id, conn)

        if not expenses:
            return None

        return create_expense_chart(expenses)