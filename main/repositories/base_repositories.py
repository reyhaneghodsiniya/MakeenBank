class BaseRepositories:
    def __init__(self,pool):
        self.pool=pool
    async def fetchone(self,query,params=()):
        async with self.pool.connection()as conn:
            async with conn.cursor() as cursor:
                await cursor.execute(query,params)
                return await cursor.fetchone()
    async def fetchall(self,query,params=()):
        async with self.pool.connection()as conn:
            async with conn.cursor() as cursor:
                await cursor.execute(query,params)
                await cursor.fetchall()
    async def commit(self,query,params=()):
        async with self.pool.connection()as conn:
            async with conn.cursor() as cursor:
                await cursor.execute(query,params)
                await cursor.commit()
