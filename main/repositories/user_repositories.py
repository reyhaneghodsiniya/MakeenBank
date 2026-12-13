class UserRepositories(BaseRepositories):
    def __init__(self,pool):
        super().__init__(pool)
    
    async def get_user_by_telegram_id(self,telegram_id,conn=None):
        row= await self.fetchone(
            '''
                SELECT * FROM users WHERE telegram_id= %s
            ''',
            (telegram_id,),
            conn=conn
        )
        if row is None:
            return None
        return User(*row)
    async def show_users(self):
        return await self.fetchall(
                  '''
                    SELECT * FROM users
                 '''  
                )
    async def update_user(self,new_pin,user_id):
         return await self.commit(
                 ''''
                     UPDATE users
                     SET pin=%s
                     WHERE user_id=%s
                 ''',
                    (new_pin,user_id)
                 )
    async def update_balance(self, user_id, amount, conn=None):
        return await self.commit(
            '''
                UPDATE users
                SET balance = balance + %s
                WHERE user_id = %s
            ''',
            (amount, user_id),
            conn=conn
        )
    async def deactive_user(self,user_id):
         return await self.commit(
             '''
                    UPDATE users
                    SET is_active = False
                    WHERE user_id = %s
             ''',
             (user_id,)
         )
    async def active_user(self,user_id):
         return await self.commit(
             '''
                    UPDATE users
                    SET is_active = True
                    WHERE user_id = %s
             ''',
             (user_id,)
         )
    async def add_user(self,telegram_id,pin,account_number,balance):
        return await self.commit(
                    '''
                     INSERT INTO users(telegram_id,pin,account_number,balance) VALUES(%s,%s,%s,%s)
                    ''',
                    (telegram_id,pin,account_number,balance) 
                )
    
    async def get_user_by_id(self,user_id):
            row= await self.fetchone( 
                    "SELECT * FROM users WHERE user_id = %s",
                    (user_id,)
                )
            if row is None:
                return None
            return User(*row)
    async def get_user_balance_for_update(self, user_id, conn=None):
        return await self.fetchone(
            '''
                SELECT balance FROM users
                WHERE user_id = %s
                FOR UPDATE
            ''',
            (user_id,),
            conn=conn
        )
    async def get_user_balance(self, user_id):
        return await self.fetchone(
            '''
                SELECT balance FROM users
                WHERE user_id = %s
            ''',
            (user_id,)
        )
    async def get_user_by_accountnumber(self, account_number, conn=None):
        return await self.fetchone(
            '''
                SELECT user_id, balance
                FROM users
                WHERE account_number = %s
            ''',
            (account_number,),
            conn=conn
         )
        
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