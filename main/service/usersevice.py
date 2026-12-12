import bcrypt
class UserService:
    def __init__(self,pool,user_repository):
        self.pool=pool
        self.user_repository=user_repository
    async def login(self, telegram_id, pin):
        async with self.pool.connection() as conn:
            user = await self.user_repository.get_user_by_telegram_id(telegram_id,conn=conn)
            if user is None:
                raise ValueError("User not found. Please register.")
            stored_pin = user[2] 
            if not bcrypt.checkpw(pin.encode("utf-8"),stored_pin.encode("utf-8")): #این تابع میاد  دو تا پینو مقایسه میکنه  بود  بایتشونو اگه مساوی بود ترو برمیگردونه 
                raise ValueError("Invalid PIN.")
            return user # تو هندلر باید نشست رو اوکی کنیم 
    async def register(self,telegram_id,pin,account_number,balance=0):
            hashed_pin = bcrypt.hashpw(pin.encode("utf-8"),bcrypt.gensalt()).decode("utf-8")
            await self.user_repository.add_user(telegram_id,hashed_pin,account_number,balance)
    async def show_balance(self, user_id):
        return await self.user_repository.get_user_balance(user_id)        
    async def update_user():
        pass
    async def delete_user():
        pass
    async def show_users():
        pass
