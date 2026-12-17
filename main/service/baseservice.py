from contextlib import asynccontextmanager

class BaseServices:
    def __init__(self, pool):
        self.pool = pool

    @asynccontextmanager
    async def get_connection_and_transaction(self):
        async with self.pool.connection() as connection:
            async with connection.transaction():
                yield connection
    
    async def check_admin(self, user_id,conn=None):
        admin = await self.user_repository.get_user_by_id(user_id,conn)

        if admin is None or admin.role != "admin" or not admin.is_active:
            raise PermissionError("Access denied.")
        
    async def attribute_exists(self,attribute_id , repository,conn=None):
        attribute= await repository.get_user_by_id(attribute_id,conn)
        if attribute is None:
            raise ValueError(" not found ")