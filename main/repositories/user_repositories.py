from main.database.connection import pool

def get_user_by_accountnumber():
    pass
def get_user_by_telegram_id():
    pass
def show_users():
    pass
def update_user():
    pass
def remove_user():
    pass
def add_user():
    pass
async def get_user_by_id(user_id):
   async with pool.connection() as conn:# یک کانکشن از پول میگیره و بعده برمیگردونه
        async with conn.cursor() as cursor:# ابزاریه برای کار با کویری
            await cursor.execute( # قابلیت اون ابزار 
                "SELECT * FROM users WHERE user_id = %s",
                (user_id,)
            )
            return await cursor.fetchone() #قابلیت اون ابزار 
        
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