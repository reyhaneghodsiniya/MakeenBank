from contextlib import asynccontextmanager

class BaseRepositories:
    def __init__(self, pool):
        self.pool = pool

    @asynccontextmanager# خروجی ما کانتکش منیجره و ما باید مدیریتش کنیم / مدیریت توقف و ادامه رو انجام می‌ده.
    async def get_connection(self, conn=None):

        if conn is not None:
            yield conn

        else:
            async with self.pool.connection() as connection:
                yield connection # از یلد استفاده می‌کنیم چون می‌خوایم اتصال دیتابیس رو تحویل بگیریم، ازش استفاده کنیم و بعد از اتمام کار، اتصال رو درست آزاد کنیم. 

    async def fetchone(self, query, params=(), conn=None):
        async with self.get_connection(conn) as connection:
            async with connection.cursor() as cursor:
                await cursor.execute(query, params)
                return await cursor.fetchone()

    async def fetchall(self, query, params=(), conn=None):
        async with self.get_connection(conn) as connection:
            async with connection.cursor() as cursor:
                await cursor.execute(query, params)
                return await cursor.fetchall()

    async def commit(self, query, params=(), conn=None):
        if conn is not None:
            async with self.get_connection(conn) as connection:
                async with connection.cursor() as cursor:
                    await cursor.execute(query, params)
        else:
            async with self.pool.connection() as connection:
                async with connection.transaction():
                    async with connection.cursor() as cursor:
                        await cursor.execute(query, params)
