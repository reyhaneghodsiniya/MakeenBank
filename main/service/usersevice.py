import bcrypt
class UserService(BaseServices):
    def __init__(self,pool,user_repository):
        self.pool=pool
        self.user_repository=user_repository

    async def check_user_for_login(self, telegram_id):
        user = await self.user_repository.get_user_by_telegram_id(telegram_id)
        if user is None:
            return None, "register"
        if not user.is_active:
            return None, "inactive"
        return user, "login"

    async def login(self, telegram_id, pin):
        async with self.pool.connection() as conn:
            user = await self.user_repository.get_user_by_telegram_id(telegram_id,conn=conn)
            if user is None:
                raise ValueError("User not found. Please register.")
            if not user.is_active:
                raise ValueError("Your account is deactivated.")
            stored_pin = user.pin 
            if not bcrypt.checkpw(pin.encode("utf-8"),stored_pin.encode("utf-8")): #این تابع میاد  دو تا پینو مقایسه میکنه  بود  بایتشونو اگه مساوی بود ترو برمیگردونه 
                raise ValueError("Invalid PIN.")
            return user # تو هندلر باید نشست رو اوکی کنیم 
        
    async def register(self,telegram_id,pin,account_number,balance=0):
            if not pin.isdigit() or len(pin) != 10:
                raise ValueError("PIN must contain exactly 10 digits.")
            hashed_pin = bcrypt.hashpw(pin.encode("utf-8"),bcrypt.gensalt()).decode("utf-8")
            await self.user_repository.add_user(telegram_id,hashed_pin,account_number,balance)
            
    async def show_balance(self, user_id):
        balance=await self.user_repository.get_user_balance(user_id)
        return balance[0]      
      
    async def update_user(self,new_pin,user_id):
        if not new_pin.isdigit() or len(new_pin) != 10:
            raise ValueError("PIN must contain exactly 10 digits.")
        hashed_pin = bcrypt.hashpw(new_pin.encode("utf-8"),bcrypt.gensalt()).decode("utf-8")
        await self.user_repository.update_user(hashed_pin,user_id)
        
    async def deactive_user(self , user_id ):
        user= await self.user_repository.get_user_by_id(user_id)
        if user is None:
            raise ValueError("User not found ")
        await self.user_repository.deactive_user(user_id)
    async def active_user(self,user_id):
        user= await self.user_repository.get_user_by_id(user_id)
        if user is None:
            raise ValueError("User not found ")
        await self.user_repository.active_user(user_id)
    
    async def show_users(self, admin_id):
        admin = await self.user_repository.get_user_by_id(admin_id)
        if admin.role != "admin":
            raise PermissionError("Access denied.")
        return await self.user_repository.show_users()
    