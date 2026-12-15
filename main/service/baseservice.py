from contextlib import asynccontextmanager

class BaseServices:
    def __init__(self, pool):
        self.pool = pool

    @asynccontextmanager
    async def get_connection_and_transaction(self):
        async with self.pool.connection() as connection:
            async with connection.transaction():
                yield connection