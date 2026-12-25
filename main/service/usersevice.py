import secrets

import bcrypt
from psycopg.errors import UniqueViolation

from main.service.baseservice import BaseServices
from main.utils.validators import normalize_pin
class EmailAlreadyUsedError(ValueError):
    pass
class UserService(BaseServices):
    def __init__(self,pool,user_repository,email_service):
        super().__init__(pool)
        self.user_repository=user_repository
        self.email_service = email_service

    async def check_user_for_login(self, telegram_id):
        user = await self.user_repository.get_user_by_telegram_id(telegram_id)
        if user is None:
            return None, "register"
        if not user.is_active:
            return None, "inactive"
        return user, "login"

    async def login(self, telegram_id, pin):
        user, status = await self.check_user_for_login(telegram_id)
        if status != "login":
            raise ValueError("Login is not possible.")
        pin = normalize_pin(pin)
        if not bcrypt.checkpw(pin.encode("utf-8"), user.pin.encode("utf-8")): #این تابع میاد  دو تا پینو مقایسه میکنه  بود  بایتشونو اگه مساوی بود ترو برمیگردونه 
            raise ValueError("Invalid PIN.")
        return user

    async def register(self,telegram_id,pin,email):
        pin = normalize_pin(pin)
        hashed_pin = bcrypt.hashpw(pin.encode("utf-8"),bcrypt.gensalt()).decode("utf-8")
        try:
            async with self.get_connection_and_transaction() as conn:
                if await self.user_repository.get_user_by_telegram_id(telegram_id, conn) is not None:
                    raise ValueError("Already registered.")
                if await self.user_repository.get_by_attribute({"email":email},conn):
                    raise EmailAlreadyUsedError("email already used")
                while True:
                    account_number=''.join(secrets.choice('0123456789') for _ in range(10))
                    if not await self.user_repository.account_number_exists(account_number,conn):
                        break
                await self.user_repository.add_user(
                    {"telegram_id": telegram_id, "pin": hashed_pin, "account_number": account_number,"email":email},
                    conn,
                )
        except UniqueViolation as error:
            raise ValueError("Already registered.") from error
        return account_number

    async def show_balance(self, user_id):
        balance=await self.user_repository.get_user_balance(user_id)
        return balance     
      
    async def update_user(self,new_pin,old_pin,user_id):
        user=await self.user_repository.get_user_by_id(user_id)
        if not bcrypt.checkpw(normalize_pin(old_pin).encode("utf-8"),user.pin.encode("utf-8")):
            raise ValueError("Invalid current PIN.")
        new_pin = normalize_pin(new_pin)
        hashed_pin = bcrypt.hashpw(new_pin.encode("utf-8"),bcrypt.gensalt()).decode("utf-8")
        await self.user_repository.update_user(hashed_pin,user_id)
        
    async def find_by_account_number(self, admin_id, account_number):
        await self.check_admin(admin_id)
        return await self.user_repository.get_user_by_accountnumber(account_number)

    async def deactive_user(self ,admin_id, user_id ):
        await self.check_admin(admin_id)
        await self.attribute_exists(user_id, self.user_repository)
        await self.user_repository.deactive_user(user_id)
        email = await self.user_repository.get_user_email(user_id)
        if email:
            try:
                await self.email_service.send_email(
                    email,
                    "Account Deactivated",
                    "Your MakeenBank account has been deactivated."
                )
            except Exception:
                pass
            
    async def active_user(self,admin_id,user_id):
        await self.check_admin(admin_id)
        await self.attribute_exists(user_id, self.user_repository)
        await self.user_repository.active_user(user_id)
        email = await self.user_repository.get_user_email(user_id)
        if email:
            try:
                await self.email_service.send_email(
                    email,
                    "Account Activated",
                    "Your MakeenBank account has been activated."
                )
            except Exception as error:
                pass
    
    async def show_users(self, admin_id):
        await self.check_admin(admin_id)
        return await self.user_repository.get_users()
    
    async def show_profile(self,user_id):
        return await self.user_repository.get_profile(user_id)
    
    async def update_user_email(self,user_id,email,conn=None):
        if await self.user_repository.get_by_attribute({"email":email},conn):
                    raise EmailAlreadyUsedError("email already used")
        await self.user_repository.update_email_user(email,user_id,conn)
        