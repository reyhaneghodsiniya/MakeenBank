from main.models.user import User
from main.repositories.base_repositories import BaseRepositories
class UserRepositories(BaseRepositories):
    def __init__(self,pool):
        super().__init__(pool,User,'users')
    
    async def get_user_by_telegram_id(self,telegram_id,conn=None):
        conditions={'telegram_id':telegram_id}
        return  await self.get_by_attribute(conditions,conn)
    
    async def get_users(self,conn=None):
        return await self.get_table(conn)
    
    async def update_user(self,new_pin,user_id,conn=None):
        condition={'user_id':user_id}
        await self.update('pin',new_pin,condition,conn)

    async def update_email_user(self,email,user_id,conn=None):
        condition={'user_id':user_id}
        await self.update('email',email,condition,conn)
    
    async def update_balance(self, user_id, amount, conn=None):
        balance=await self.get_user_balance_for_update(user_id,conn)
        new_balance=balance+amount
        await self.update('balance',new_balance,{'user_id':user_id},conn)
        
    async def deactive_user(self,user_id,conn=None):
        await self.update('is_active',False,{'user_id':user_id},conn)
        
    async def active_user(self,user_id,conn=None):
        await self.update('is_active',True,{'user_id':user_id},conn)
        
    async def add_user(self, data: dict,conn=None):
        return await self.insert(data,'user_id', conn)
    
    async def get_user_by_id(self,user_id,conn=None):
        conditions={'user_id':user_id}
        return await self.get_by_attribute(conditions,conn)
    
    async def get_user_by_accountnumber(self, account_number, conn=None):
        conditions={'account_number':account_number}
        return  await self.get_by_attribute(conditions,conn)
    
    async def account_number_exists(self, account_number, conn=None):
        return await self.attribute_exists({'account_number': account_number},conn)
    
    async def user_exists(self, user_id, conn=None):
        conditions = {'user_id': user_id}
        return await self.attribute_exists(conditions, conn)
    
    async def get_user_balance_for_update(self, user_id, conn=None):
        result= await self.fetchone(
            '''
                SELECT balance FROM users
                WHERE user_id = %s
                FOR UPDATE
            ''',
            (user_id,),
            conn=conn
        )
        if result==None:
            return None
        return result[0]
    async def get_user_balance(self, user_id,conn=None):
        result= await self.fetchone(
            '''
                SELECT balance FROM users
                WHERE user_id = %s
            ''',
            (user_id,),
            conn=conn
        )
        if result==None:
            return None
        return result[0]
    
    async def get_profile(self, user_id, conn=None):
        return await self.get_columns_by_attribute(['account_number', 'balance', 'created_at','email'],'user_id',user_id,conn=conn)
    
    async def get_user_email(self, user_id, conn=None):
        user = await self.get_user_by_id(user_id, conn=conn)
        return user.email 

    # async def get_user_by_id(user_id):
    #     async with pool.connection() as conn:# یک کانکشن از پول میگیره و بعده برمیگردونه
    #         async with conn.cursor() as cursor:# ابزاریه برای کار با کویری
    #             await cursor.execute( # قابلیت اون ابزار 
    #                 "SELECT * FROM users WHERE user_id = %s",
    #                 (user_id,)
    #             )
    #     return await cursor.fetchone() #قابلیت اون ابزار 
        
#cursor.close() 
#fetchall # همه ردیف های نتیجه رو بر میگردونه
#fetchmany()
#cursor.executemany(
#     "INSERT INTO products (name, price) VALUES (%s, %s)",
#     [
#         ("Laptop", 500),
#         ("Phone", 300),
#         ("Tablet", 200)
#     ]
# )

#class Cursor:کارمند هر باجه / کلاسه
#     def execute(self): متوده
#         print("SQL executed!")


# class Connection:  باجع / کلاسه
#     def cursor(self):
#         return Cursor()


# class ConnectionPool: بانک با 5 باجه  / کلاسه
#     def connection(self):
#         return Connection()

#  وقتی ربات ایسینکه دیتابیس هم باید ایسینک باشه تا باعث مسدود شدن ایونت لوپ نشه