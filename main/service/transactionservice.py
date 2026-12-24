import os
import aiosmtplib
from email.message import EmailMessage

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

    async def send_email(self, receiver_email, subject, body):
        message = EmailMessage()
        message["From"] = os.getenv("EMAIL_ADDRESS")
        message["To"] = receiver_email
        message["Subject"] = subject
        message.set_content(body, charset="utf-8")
        await aiosmtplib.send(
            message,
            hostname="smtp.gmail.com",
            port=465,
            use_tls=True,
            username=os.getenv("EMAIL_ADDRESS"),
            password=os.getenv("EMAIL_PASSWORD")
        )
    async def notify_user(self, user_id, subject, body):
        email = await self.user_repository.get_user_email(user_id)
        if email:
            await self.send_email(email, subject, body)

    def _validate_amount(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        
    async def _check_balance(self, user_id, amount, conn):
        balance = await self.user_repository.get_user_balance_for_update(user_id,conn=conn)
        if amount > balance:
            raise ValueError("Insufficient balance. Please enter a valid amount.")
        
    async def _change_balance(self, user_id, amount, transaction_type,transaction_category=None, conn=None):
        await self.user_repository.update_balance(user_id,amount if transaction_type == "deposit" else -amount,conn=conn)
        return await self.transaction_repository.add_transaction(user_id,transaction_type,transaction_category,amount,conn=conn)
        
    async def deposit(self, user_id, amount, conn=None):
        self._validate_amount(amount)

        if conn is not None:
            await self._change_balance(user_id, amount, "deposit", conn)
        else:
            async with self.get_connection_and_transaction() as conn:
                await self._change_balance(user_id, amount, "deposit", conn)
            await self.notify_user(
                user_id,
             "واریز موفق",
             f"مبلغ {amount} تومان با موفقیت به حساب شما واریز شد."
            )
                
    async def withdraw(self, user_id, amount, conn=None):
        self._validate_amount(amount)
        if conn is not None:
            await self._check_balance(user_id, amount, conn)
            await self._change_balance(user_id, amount, "withdraw",conn)
        else:
            async with self.get_connection_and_transaction() as conn:
                await self._check_balance(user_id, amount, conn)
                await self._change_balance(user_id, amount, "withdraw", conn)
            await self.notify_user(
                user_id,
             "برداشت موفق",
             f"مبلغ {amount} تومان با موفقیت از حساب شما برداشت شد."
            )

    async def transfer(self, user_id, account_number, amount, conn=None):
        self._validate_amount(amount)
        receiver = await self.user_repository.get_user_by_accountnumber(account_number, conn=conn)
        if receiver is None:
            raise ValueError("Receiver account not found.")
        receiver_id = receiver.user_id
        if receiver_id == user_id:
            raise ValueError("You cannot transfer money to your own account.")
        if conn is not None:
            await self.withdraw(user_id, amount, conn=conn)
            await self.deposit(receiver_id, amount, conn=conn)
        else:
            async with self.get_connection_and_transaction() as conn:
                await self.withdraw(user_id, amount, conn=conn)
                await self.deposit(receiver_id, amount, conn=conn)
             # ایمیل به فرستنده
            await self.notify_user(user_id,
               "انتقال وجه موفق",
               f"مبلغ {amount} تومان با موفقیت از حساب شما به حساب مقصد منتقل شد."
             )
              # ایمیل به گیرنده
            await self.notify_user(receiver_id,
              "واریز وجه موفق",
                f"مبلغ {amount} تومان از طریق انتقال وجه به حساب شما واریز شد."
             )
    async def payment(self, user_id, amount, transaction_category):
        self._validate_amount(amount)
        if transaction_category not in VALID_PAYMENT_CATEGORIES:
            raise ValueError("Invalid payment category.")
        async with self.get_connection_and_transaction() as conn:
                await self._check_balance(user_id, amount, conn)
                await self._change_balance(user_id,amount,"payment",transaction_category,conn)
        await self.notify_user(
            user_id,
         "پرداخت موفق",
         f"پرداخت شما به مبلغ {amount} تومان با موفقیت انجام شد.\n"
         f"دسته‌بندی پرداخت: {transaction_category}"
        )
                
    async def search_transaction(self,admin_id,transaction_id):
        await self.check_admin(admin_id)
        return await self.transaction_repository.get_transaction_by_id(transaction_id)

    async def show_all_transactions(self,admin_id):
        await self.check_admin(admin_id)
        return await self.transaction_repository.get_all_transactions()
    
    async def show_recant_transactions(self,admin_id):
        await self.check_admin(admin_id)
        return await self.transaction_repository.get_recent_transactions()
    
    async def show_transaction_by_date_range(self,admin_id):
        await self.check_admin(admin_id)
        return await self.transaction_repository.get_transaction_by_date_range()