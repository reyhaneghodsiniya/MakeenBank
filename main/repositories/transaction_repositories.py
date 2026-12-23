from main.repositories.base_repositories import BaseRepositories
from main.models.transaction import Transaction
class TransactionRepositories(BaseRepositories):
    def __init__(self,pool):
        super().__init__(pool,Transaction,'transactions')
        
    async def add_transaction (self,data:dict,conn=None):
        return await self.insert(data,'transaction_id',conn)
        
    async def get_transacton_by_id(self,transaction_id,conn=None):
        conditions={'transaction_id':transaction_id}
        return await self.get_by_attribute(conditions,conn)
    
    async def get_user_transacton_by_id(self,transaction_id,user_id,conn=None):
        conditions={'transaction_id':transaction_id,'user_id':user_id}
        return await self.get_by_attribute(conditions,conn)
    
    async def get_user_transactions(self,user_id,conn=None):
        conditions={'user_id':user_id}
        return await self.get_all_by_attribute(conditions,conn)
    
    async def get_all_transactions(self,conn=None):
        return await self.get_table(conn)
    
    async def get_user_transactions_by_type(self,user_id,transaction_type,conn=None):
        conditions={'user_id':user_id,'transaction_type':transaction_type}
        return await self.get_all_by_attribute(conditions,conn)
    
    async def get_transaction_by_date_range(self,start_date,end_date,conn=None):
        # end_date خودش هم داخل بازه حساب می‌شود
        return await self.fetchall_model(
            """
                SELECT * FROM transactions
                WHERE created_at >= %s::date AND created_at < %s::date + 1
                ORDER BY created_at DESC
            """,
            (start_date,end_date),
            conn=conn
        )
    
    async def get_user_transaction_by_date_range(self,user_id,start_date,end_date,conn=None):
        return await self.fetchall_model(
            """
                SELECT * FROM transactions
                WHERE user_id = %s AND created_at >= %s::date AND created_at < %s::date + 1
                ORDER BY created_at DESC
            """,
            (user_id,start_date,end_date),
            conn=conn
        )
    
    async def get_user_transaction_count(self,user_id,conn=None):
        return await self.count('user_id',user_id,conn)
    
    async def get_recent_transactions(self, user_id,conn=None):
        
        return await self.fetchall_model(
            """
                SELECT * FROM transactions WHERE user_id = %s
                AND created_at >= NOW() - INTERVAL '1 month'
                ORDER BY created_at DESC
            """,
            (user_id,),
            conn=conn
        )
    async def recent_transactions(self,conn=None):
        return await self.fetchall_model(
            '''
                SELECT * FROM transactions WHERE created_at>= NOW()-INTERVAL '1 month'
                ORDER BY created_at DESC
            ''',
            (),
            conn=conn
        )
        
    async def get_user_monthly_expenses(self, user_id, conn=None):
        return await self.fetchall(
            """
            SELECT transaction_category, SUM(amount) AS total
            FROM transactions
            WHERE user_id = %s
            AND transaction_type = 'withdraw'
            AND transaction_category IS NOT NULL
            AND created_at >= NOW() - INTERVAL '1 month'
            GROUP BY transaction_category
            """,
            (user_id,),
            conn=conn
        )