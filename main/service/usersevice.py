import bcrypt
import secrets
class UserService(BaseServices):
    def __init__(self,pool,user_repository):
        super().__init__(pool)
        self.user_repository=user_repository

    async def check_user_for_login(self, telegram_id,pin):
        user = await self.user_repository.get_user_by_telegram_id(telegram_id)
        if user is None:
            return None, "register"
        if not user.is_active:
            return None, "inactive"
        stored_pin = user.pin 
        if not bcrypt.checkpw(pin.encode("utf-8"),stored_pin.encode("utf-8")): #این تابع میاد  دو تا پینو مقایسه میکنه  بود  بایتشونو اگه مساوی بود ترو برمیگردونه 
            raise ValueError("Invalid PIN.")
        return user, "login"

    async def register(self,telegram_id,pin,email,balance=0):
        async with self.get_connection_and_transaction() as conn: 
            if not pin.isdigit() or len(pin) != 10:
                raise ValueError("PIN must contain exactly 10 digits.")
            hashed_pin = bcrypt.hashpw(pin.encode("utf-8"),bcrypt.gensalt()).decode("utf-8")
            if await self.user_repository.get_user_by_email(email, conn) is not None:
                raise ValueError("Email already exists.")
            while True:
                account_number=''.join(secrets.choice('0123456789') for _ in range(16))
                if not await self.user_repository.account_number_exists(account_number,conn):
                    break
            data={'telegram_id':telegram_id,'pin':hashed_pin,'account_number':account_number,'balance':balance,"email": email}
            return await self.user_repository.add_user(data,conn)
            
    async def show_balance(self, user_id):
        balance=await self.user_repository.get_user_balance(user_id)
        return balance     
      
    async def update_user(self,new_pin,old_pin,user_id):
        user=await self.user_repository.get_user_by_id(user_id)
        if not bcrypt.checkpw(old_pin.encode("utf-8"),user.pin.encode("utf-8")):
            raise ValueError("Invalid current PIN.")
        if not new_pin.isdigit() or len(new_pin) != 10:
            raise ValueError("PIN must contain exactly 10 digits.")
        hashed_pin = bcrypt.hashpw(new_pin.encode("utf-8"),bcrypt.gensalt()).decode("utf-8")
        await self.user_repository.update_user(hashed_pin,user_id)
        
    async def deactive_user(self ,admin_id, user_id ):
        await self.check_admin(admin_id)
        await self.attribute_exists(user_id, self.user_repository)
        await self.user_repository.deactive_user(user_id)
    async def active_user(self,admin_id,user_id):
        await self.check_admin(admin_id)
        await self.attribute_exists(user_id, self.user_repository)
        await self.user_repository.active_user(user_id)
    
    async def show_users(self, admin_id):
        await self.check_admin(admin_id)
        return await self.user_repository.show_users()
    